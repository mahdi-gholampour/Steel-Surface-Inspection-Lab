"""Exercise file loading, actual subprocess CLI and the output contract."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

from steel_inspection.__main__ import load_png, read_settings
from steel_inspection.simulator import make_sample
from steel_inspection.reporting import overlay, error_map, save_gallery

ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    return subprocess.run([sys.executable,"-m","steel_inspection",*map(str,args)],
                          cwd=ROOT, capture_output=True,text=True,timeout=30)


class CliTests(unittest.TestCase):
    def test_inspect_generated_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            image = p/"frame.png"
            Image.fromarray(make_sample("test","scratch",1).image).save(image)
            result = cli("inspect",image,"--output",p/"run")
            self.assertEqual(result.returncode,0,result.stderr)
            record = json.loads((p/"run"/"inspection.json").read_text())
            self.assertEqual(record,json.loads(result.stdout))
            self.assertEqual(record["image_sha256"],hashlib.sha256(image.read_bytes()).hexdigest())
            with Image.open(p/"run"/"mask.png") as im:
                self.assertEqual(int((np.asarray(im)>0).sum()),record["flagged_pixels"])
            for name in ("overlay.png","residual.png"):
                with Image.open(p/"run"/name) as im:
                    self.assertEqual(im.size,(216,144))

    def test_invalid_image_no_partial_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            f = p/"bad.png"
            f.write_bytes(b"not a PNG")
            result = cli("inspect",f,"--output",p/"run")
            self.assertEqual(result.returncode,2)
            self.assertFalse((p/"run").exists())
            self.assertEqual(result.stdout,"")
            self.assertNotIn("Traceback",result.stderr)

    def test_non_png_disguised_as_png_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            fake = p / "disguised.png"
            Image.new("RGB", (64, 64)).save(fake, format="JPEG")
            result = cli("inspect", fake, "--output", p / "run")
            self.assertEqual(result.returncode, 2)
            self.assertFalse((p / "run").exists())
            self.assertEqual(result.stdout, "")

    def test_existing_directory_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            image=p/"frame.png"
            Image.fromarray(make_sample("test","clean",0).image).save(image)
            out=p/"run"
            out.mkdir()
            (out/"sentinel").write_text("unchanged")
            result=cli("inspect",image,"--output",out)
            self.assertEqual(result.returncode,2)
            self.assertEqual((out/"sentinel").read_text(),"unchanged")
            self.assertEqual(list(out.iterdir()),[out/"sentinel"])

    def test_config_settings_applied(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            image=p/"frame.png"
            Image.fromarray(make_sample("test","scratch",0).image).save(image)
            config=p/"config.json"
            expected={"method":"global","threshold":30,"min_area":12}
            config.write_text(json.dumps(expected))
            result=cli("inspect",image,"--config",config,"--output",p/"run")
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(result.stdout)["settings"],expected)

    def test_png_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.png"
            Image.new("RGBA",(64,64)).save(p)
            with self.assertRaises(ValueError):
                load_png(p)
            Image.new("L",(10,10)).save(p)
            with self.assertRaises(ValueError):
                load_png(p)

    def test_settings_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"config.json"
            p.write_text('{"method":"local","threshold":20}')
            with self.assertRaises(ValueError):
                read_settings(p)

    def test_duplicate_config_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"config.json"
            p.write_text('{"method":"local","threshold":20,"threshold":12,"min_area":6}')
            with self.assertRaises(ValueError):
                read_settings(p)

    def test_gallery_preserves_distinct_error_colors(self):
        sample = make_sample("test", "scratch", 0)
        record = {"status": "review_required", "regions": []}
        mask = sample.truth.copy()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gallery.png"
            save_gallery([(sample, record, mask)], path, "detrended")
            with Image.open(path) as image:
                self.assertEqual(image.mode, "RGB")
                y = image.height - 23
                self.assertEqual(image.getpixel((13, y+1)), (65,195,141))
                self.assertEqual(image.getpixel((99, y+1)), (247,158,69))
                self.assertEqual(image.getpixel((185, y+1)), (230,83,106))

    def test_overlay_and_error_map_colors(self):
        frame=np.full((4,4),100,dtype=np.uint8)
        mask=np.zeros((4,4),dtype=bool)
        truth=np.zeros_like(mask)
        mask[1,1]=truth[1,1]=True
        mask[2,2]=True
        truth[3,3]=True
        out=np.asarray(overlay(frame,mask,[]))
        np.testing.assert_array_equal(out[0,0],[100,100,100])
        self.assertGreater(out[1,1,0],out[1,1,1])
        err=np.asarray(error_map(truth,mask))
        np.testing.assert_array_equal(err[1,1],[65,195,141])
        np.testing.assert_array_equal(err[2,2],[247,158,69])
        np.testing.assert_array_equal(err[3,3],[230,83,106])


if __name__ == "__main__":
    unittest.main()
