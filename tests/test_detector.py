"""Independent geometry and decision-contract checks."""

import unittest
import numpy as np

from steel_inspection.detector import (
    Settings, validate_frame, quality_reason, anomaly_score,
    threshold_mask, inspect_frame, describe_regions,
)
from steel_inspection.metrics import pixel_counts, summarize
from steel_inspection.simulator import make_sample, samples
from steel_inspection.benchmark import calibrate, evaluate


def textured():
    y, x = np.mgrid[:64, :80]
    return (120 + 3 * ((x+y) % 4)).astype(np.uint8)


class DetectorTests(unittest.TestCase):
    def test_invalid_settings(self):
        for kwargs in ({"method": "other"}, {"threshold": True}, {"threshold": float("nan")},
                       {"threshold": float("inf")}, {"threshold": 0},
                       {"min_area": True}, {"min_area": 0}, {"min_area": 10001}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                Settings(**kwargs)

    def test_invalid_frames(self):
        for frame in (np.zeros((20,20), dtype=np.uint8), np.zeros((64,64,3), dtype=np.uint8),
                      np.zeros((64,64), dtype=float), np.zeros((1025,1025), dtype=np.uint8)):
            with self.subTest(shape=frame.shape), self.assertRaises(ValueError):
                validate_frame(frame)

    def test_blank_abstains(self):
        for level in (0,128,255):
            record, mask, score = inspect_frame(np.full((64,64), level, dtype=np.uint8))
            self.assertEqual(record["status"], "uninspectable")
            self.assertTrue(record["operator_review_required"])
            self.assertFalse(mask.any())
            self.assertFalse(score.any())

    def test_clipping_quality_gate(self):
        frame = textured()
        frame[:20] = 255
        self.assertEqual(quality_reason(frame), "excessive_clipping")

    def test_clean_textured_frame(self):
        record, mask, _ = inspect_frame(textured())
        self.assertEqual(record["status"], "no_anomaly_flagged")
        self.assertFalse(record["operator_review_required"])
        self.assertFalse(mask.any())

    def test_bright_and_dark_regions(self):
        frame = textured()
        frame[10:20,10:22] = 45
        frame[40:50,50:62] = 210
        record, mask, _ = inspect_frame(frame, Settings(threshold=30,min_area=6))
        self.assertEqual(record["status"], "review_required")
        self.assertTrue(mask[15,16])
        self.assertTrue(mask[45,56])
        self.assertGreaterEqual(len(record["regions"]), 2)

    def test_global_gradient_false_response(self):
        frame = np.tile(np.linspace(70,170,96,dtype=np.uint8), (64,1))
        global_score = anomaly_score(frame,"global")
        local_score = anomaly_score(frame,"local")
        self.assertGreater(np.mean(global_score), np.mean(local_score))

    def test_component_area_and_inclusive_threshold(self):
        score = np.zeros((8,8), dtype=np.float32)
        score[1:3,1:3] = 20
        score[6,6] = 30
        mask = threshold_mask(score, Settings(threshold=20,min_area=4))
        self.assertEqual(int(mask.sum()), 4)
        self.assertTrue(mask[1,1])
        self.assertFalse(mask[6,6])

    def test_diagonal_connectivity(self):
        score = np.zeros((8,8), dtype=np.float32)
        score[1,1] = score[2,2] = 30
        self.assertEqual(int(threshold_mask(score, Settings(min_area=2)).sum()), 2)

    def test_bbox_exclusive_and_peak(self):
        mask = np.zeros((8,8), dtype=bool)
        mask[2:4,3:6] = True
        score = np.where(mask, 42, 0).astype(np.float32)
        self.assertEqual(describe_regions(mask,score), [
            {"region_id":1,"bbox_xyxy":[3,2,6,4],"area_px":6,"peak_residual":42.0}
        ])

    def test_no_mutation_and_determinism(self):
        frame = make_sample("test","mixed",2).image
        before = frame.copy()
        a, am, ac = inspect_frame(frame)
        b, bm, bc = inspect_frame(frame)
        self.assertEqual(a,b)
        np.testing.assert_array_equal(frame,before)
        np.testing.assert_array_equal(am,bm)
        np.testing.assert_array_equal(ac,bc)

    def test_generated_geometry_invariants(self):
        for i in range(6):
            frame = make_sample("test","mixed",i).image
            record, mask, _ = inspect_frame(frame)
            self.assertEqual(sum(r["area_px"] for r in record["regions"]), int(mask.sum()))
            for r in record["regions"]:
                x1,y1,x2,y2 = r["bbox_xyxy"]
                self.assertTrue(0 <= x1 < x2 <= frame.shape[1])
                self.assertTrue(0 <= y1 < y2 <= frame.shape[0])


    def test_detrended_removes_additive_stripes_and_gradient(self):
        yy, xx = np.mgrid[:64,:80]
        frame = np.rint(105 + 24*np.sin(yy/2) + xx*.6).astype(np.uint8)
        score = anomaly_score(frame,"detrended")
        self.assertLess(float(score.max()),2)
        record, mask, _ = inspect_frame(frame, Settings(method="detrended",threshold=8))
        self.assertEqual(record["status"],"no_anomaly_flagged")
        self.assertFalse(mask.any())

    def test_detrended_preserves_small_dark_patch(self):
        yy, xx = np.mgrid[:64,:80]
        frame = np.rint(105 + 20*np.sin(yy/2) + xx*.5).astype(np.uint8)
        frame[20:27,30:39] -= 18
        record, mask, _ = inspect_frame(frame, Settings(method="detrended",threshold=8,min_area=6))
        self.assertEqual(record["status"],"review_required")
        self.assertTrue(mask[23,34])


class MetricsTests(unittest.TestCase):
    def test_known_pixel_confusion(self):
        a = np.array([[True,True],[False,False]])
        b = np.array([[True,False],[True,False]])
        self.assertEqual(pixel_counts(a,b), dict(pixel_tp=1,pixel_fp=1,pixel_fn=1,pixel_tn=1))

    def test_shape_and_dtype_guard(self):
        with self.assertRaises(ValueError):
            pixel_counts(np.zeros((2,2),dtype=bool), np.zeros((3,2),dtype=bool))
        with self.assertRaises(ValueError):
            pixel_counts(np.zeros((2,2),dtype=np.uint8), np.zeros((2,2),dtype=bool))

    def test_undefined_ratios(self):
        m = summarize([dict(status="no_anomaly_flagged",has_defect=False,pixel_tp=0,pixel_fp=0,pixel_fn=0,pixel_tn=10)])
        self.assertIsNone(m["pixel_iou"])
        self.assertIsNone(m["frame_recall"])
        self.assertEqual(m["frame_specificity"],1)

    def test_abstention_excluded_and_counted(self):
        r = dict(status="uninspectable",has_defect=True,pixel_tp=0,pixel_fp=0,pixel_fn=4,pixel_tn=6)
        m = summarize([r])
        self.assertEqual(m["abstained_frames"],1)
        self.assertEqual(m["abstained_defective_frames"],1)
        self.assertEqual(m["pixel_fn"],0)
        self.assertEqual(m["frame_fn"],0)
        self.assertIsNone(m["pixel_recall"])

    def test_frame_and_pixel_metrics(self):
        rows = [dict(status="review_required",has_defect=True,pixel_tp=3,pixel_fp=1,pixel_fn=1,pixel_tn=5),
                dict(status="review_required",has_defect=False,pixel_tp=0,pixel_fp=2,pixel_fn=0,pixel_tn=8),
                dict(status="no_anomaly_flagged",has_defect=True,pixel_tp=0,pixel_fp=0,pixel_fn=2,pixel_tn=8)]
        m = summarize(rows)
        self.assertEqual((m["frame_tp"],m["frame_fp"],m["frame_fn"],m["frame_tn"]),(1,1,1,0))
        self.assertAlmostEqual(m["pixel_iou"],3/9)
        self.assertAlmostEqual(m["pixel_f1"],6/12)
        self.assertEqual(m["frame_recall"],.5)
        self.assertEqual(m["frame_specificity"],0)


class ProtocolTests(unittest.TestCase):
    def test_disjoint_split_ids_and_pixels(self):
        a,b = make_sample("calibration","scratch",0),make_sample("test","scratch",0)
        self.assertNotEqual(a.sample_id,b.sample_id)
        self.assertFalse(np.array_equal(a.image,b.image))
        self.assertEqual(len({s.sample_id for s in samples("test",2)}),12)

    def test_simulator_reproducibility(self):
        a,b = make_sample("test","mixed",0),make_sample("test","mixed",0)
        np.testing.assert_array_equal(a.image,b.image)
        np.testing.assert_array_equal(a.truth,b.truth)
        self.assertTrue(a.truth.any())

    def test_clean_and_stress_masks(self):
        for scenario in ("clean","gradient"):
            self.assertFalse(make_sample("test",scenario,0).truth.any())
        for scenario in ("scratch","pits","patch","mixed"):
            self.assertTrue(make_sample("test",scenario,0).truth.any())
        self.assertFalse(make_sample("stress","blank",0).truth.any())
        self.assertTrue(make_sample("stress","low_contrast",0).truth.any())

    def test_calibration_rejects_test_data(self):
        with self.assertRaises(ValueError):
            calibrate(samples("test",1),"local")

    def test_calibration_grid_and_determinism(self):
        data = samples("calibration",1)
        a,b = calibrate(data,"local"),calibrate(data,"local")
        self.assertEqual(a,b)
        self.assertEqual(len(a["candidates"]),10)
        self.assertEqual(a["objective"],max(c["objective"] for c in a["candidates"]))

    def test_v2_split_disjoint_and_calibration_covers_stress(self):
        a,b,c = samples("calibration-v2",1),samples("test-v2",1),samples("stress-v2",1)
        self.assertEqual((len(a),len(b),len(c)),(10,6,4))
        self.assertEqual(len({s.sample_id for s in a+b+c}),20)
        self.assertFalse(np.array_equal(make_sample("test","scratch",0).image,
                                       make_sample("test-v2","scratch",0).image))
        with self.assertRaises(ValueError):
            calibrate(b,"detrended",protocol="v2")
        with self.assertRaises(ValueError):
            calibrate(samples("calibration",1),"detrended",protocol="v2")

    def test_v2_calibration_grid(self):
        report = calibrate(samples("calibration-v2",1),"detrended",protocol="v2")
        self.assertEqual(len(report["candidates"]),24)
        self.assertEqual(report["objective"],max(c["objective"] for c in report["candidates"]))

    def test_evaluate_counts(self):
        data = samples("test",1)
        rows, durations, gallery = evaluate(data,Settings())
        self.assertEqual(len(rows),6)
        self.assertEqual(len(durations),6)
        self.assertEqual(len(gallery),6)
        self.assertTrue(all(sum(r[k] for k in ("pixel_tp","pixel_fp","pixel_fn","pixel_tn")) == data[0].image.size for r in rows))


if __name__ == "__main__":
    unittest.main()
