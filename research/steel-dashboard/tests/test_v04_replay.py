"""v0.4: seeded mixed replay, no class omission, and run provenance."""
import json
from pathlib import Path
import tempfile
import unittest
from detection_core import list_replay_images, REPLAY_SHUFFLE_SEED, EXPECTED_CLASSES
from history import begin_run, record_replay_plan


class MixedReplayTests(unittest.TestCase):
    def test_all_images_shuffled_before_limit_not_just_first_names(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)/'val'
            folder.mkdir()
            # Grouped filenames simulate a sorted, class-clustered dataset.
            for prefix in ('a_inclusions','b_dents','c_oil','d_pits','e_punching','f_linear','g_macular'):
                for i in range(25):
                    (folder/f'{prefix}_{i:03d}.jpg').touch()
            selected=list_replay_images(folder,limit=35)
            self.assertEqual(len(selected),35)
            self.assertEqual(selected,list_replay_images(folder,limit=35))
            self.assertEqual(selected,list_replay_images(folder,limit=35,seed=REPLAY_SHUFFLE_SEED))
            self.assertEqual(selected,list_replay_images(folder,limit=175)[:35])
            self.assertGreater(len({p.name.split('_')[0] for p in selected}),5)
            self.assertTrue(any('punching' in p.name for p in selected))
            self.assertNotEqual(selected,list_replay_images(folder,limit=35,seed=43))
            self.assertEqual(len(set(selected)),len(selected))

    def test_test_split_blocked_even_with_shuffle(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'images'/'test'
            path.mkdir(parents=True)
            (path/'a.jpg').touch()
            with self.assertRaises(ValueError):
                list_replay_images(path,limit=1)

    def test_replay_plan_records_exact_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            folder=root/'val';folder.mkdir()
            for i in range(9): (folder/f'image_{i:02}.png').touch()
            picks=list_replay_images(folder,limit=5)
            run=begin_run(source_label=str(folder),model_name='YOLO26s',weights_sha='a'*64,out_root=root)
            record_replay_plan(run,picks)
            data=json.loads((run/'replay_plan.json').read_text(encoding='utf-8'))
            self.assertEqual(data['seed'],42)
            self.assertEqual(data['selected_frames'],5)
            self.assertEqual(data['file_names'],[p.name for p in picks])
            self.assertEqual(data['order'],'seeded_shuffle_before_limit')

    def test_legend_source_has_all_seven_and_zero_is_not_filtered(self):
        root=Path(__file__).parents[1]/'web'
        js=(root/'app.js').read_text(encoding='utf8')
        html=(root/'index.html').read_text(encoding='utf8')
        self.assertIn('CLASS_ORDER = Object.keys(names)',js)
        self.assertIn("counts?.[name]||0",js)
        self.assertIn('zero-class',js)
        self.assertNotIn('.filter(([,v])=>v>0)',js)
        self.assertNotIn('نسخه ۰٫۳',html)
        self.assertNotIn('قابلیت توسعه روی خط موجود',html)
        self.assertNotIn('پشتیبانی از ۷ کلاس عیب',html)
        self.assertNotIn('ثبت تاریخچه بازرسی',html)
        self.assertIn('نمای بازپخش',html)

if __name__=='__main__':
    unittest.main()
