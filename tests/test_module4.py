import unittest, tempfile, shutil, math, json, csv, sqlite3, sys
from pathlib import Path
from contextlib import closing
import pipeline as p, build_powerbi as pb, verify_workbook as vw, run_sql, install
ROOT=p.ROOT
class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.t=p.calculate();cls.s={r['metric']:r['value'] for r in cls.t['summary']}
    def test_market_anchor(self):self.assertEqual(self.s['spot_proxy'],94.96);self.assertEqual(self.s['fx_months'],42)
    def test_forward_equal_rates(self):self.assertAlmostEqual(p.forward(90,.05,.05,1),90)
    def test_forward_interest_parity(self):self.assertAlmostEqual(self.s['forward_rate']/94.96,math.exp(.01))
    def test_forward_hedge_pnl(self):
        a=self.t['hedges'][-1];self.assertAlmostEqual(a['unhedged_cost']-a['forward_cost'],400000*(a['terminal_spot']-self.s['forward_rate'])/100000)
    def test_residual_exposure(self):self.assertAlmostEqual(self.t['stress'][-1]['residual_fx_pnl']/self.t['stress'][-1]['unhedged_fx_pnl'],.2)
    def test_option_parity(self):
        o=p.option(95,100,.06,.04,.1,.5);self.assertAlmostEqual(o['call']-o['put'],95*math.exp(-.02)-100*math.exp(-.03))
    def test_tree(self):self.assertAlmostEqual(p.tree(95,95,.06,.04,.1,.5,400),p.option(95,95,.06,.04,.1,.5)['call'],delta=.015)
    def test_option_bad_sigma(self):
        with self.assertRaises(ValueError):p.option(95,95,.06,.04,0,.5)
    def test_delta(self):
        d=(p.option(95.001,95,.06,.04,.1,.5)['call']-p.option(94.999,95,.06,.04,.1,.5)['call'])/.002;self.assertAlmostEqual(d,p.option(95,95,.06,.04,.1,.5)['delta_call'],places=6)
    def test_vega(self):
        a=p.option(95,95,.06,.04,.10001,.5)['call'];b=p.option(95,95,.06,.04,.09999,.5)['call'];self.assertAlmostEqual((a-b)/.00002/100,p.option(95,95,.06,.04,.1,.5)['vega_per_point'],places=6)
    def test_futures(self):self.assertAlmostEqual(sum(r['mtm_lakh'] for r in self.t['futures']),self.t['futures'][-1]['cumulative_mtm'])
    def test_cash(self):self.assertAlmostEqual(self.t['cash'][-1]['debt'],0);self.assertTrue(all(x['closing']>=75-1e-8 for x in self.t['cash']))
    def test_bond_par(self):self.assertAlmostEqual(p.bond(100,.07,.07,5)['price'],100)
    def test_zero_coupon(self):
        a=p.bond(100,0,.05,5);self.assertAlmostEqual(a['macaulay'],5);self.assertAlmostEqual(a['price'],100/1.05**5)
    def test_bond_monotonic(self):self.assertGreater(p.bond(100,.07,.06,5)['price'],p.bond(100,.07,.08,5)['price'])
    def test_swap(self):self.assertAlmostEqual(sum(x['pv_lakh'] for x in self.t['swaps']),500*(math.expm1(.06)-.065)*sum(math.exp(-.06*y) for y in range(1,4)))
    def test_alm(self):self.assertAlmostEqual(sum(x['nii_shock_lakh'] for x in self.t['alm']),-.8);self.assertAlmostEqual(self.t['alm'][-1]['cumulative_gap'],sum(x['liquidity_gap'] for x in self.t['alm']))
    def test_tail(self):self.assertGreaterEqual(self.s['fx_es_lakh'],self.s['fx_var_lakh'])
    def test_workbook(self):self.assertEqual(vw.verify(),90)
class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.base=Path(self.tmp.name);self.root=self.base/'FIN360_Module4_Final';self.root.mkdir();shutil.copytree(ROOT/'data',self.root/'data')
    def tearDown(self):self.tmp.cleanup()
    def test_reject_missing_month(self):
        path=self.root/'data/fx.csv';lines=path.read_text().splitlines();path.write_text('\n'.join(lines[:-1]));
        with self.assertRaises(ValueError):p.calculate(self.root)
    def test_reject_bad_hedge(self):
        path=self.root/'data/config.json';d=json.loads(path.read_text());d['hedge_ratio']=1.2;path.write_text(json.dumps(d));
        with self.assertRaises(ValueError):p.calculate(self.root)
    def test_reject_nonfinite(self):
        path=self.root/'data/fx.csv';s=path.read_text().replace('81.741,','nan,');path.write_text(s)
        with self.assertRaises(ValueError):p.calculate(self.root)
    def test_sqlite_cleanup(self):
        p.run(self.root);db=self.root/'output/fin360_m4.sqlite';
        with closing(sqlite3.connect(db)) as conn:self.assertEqual(conn.execute('SELECT COUNT(*) FROM validation').fetchone()[0],44)
        db.unlink();p.run(self.root);db.unlink()
    def test_sql_read_only(self):
        p.run(self.root);shutil.copytree(ROOT/'sql',self.root/'sql');self.assertEqual(len(run_sql.run(self.root)),7);(self.root/'output/fin360_m4.sqlite').unlink()
    def test_powerbi_structure(self):
        shutil.copytree(ROOT/'powerbi/templates',self.root/'powerbi/templates');result=pb.build(self.root,self.base/'pbi');self.assertEqual(result,{'pages':8,'visuals':48,'tables':16,'measures':47})
    def test_launcher_preserve_and_backup(self):
        launch=self.base/'FIN360_Launcher';launch.mkdir();(launch/'modern_gui.py').write_text('# mock');config=launch/'modules.local.json';orig={'5':{'dashboard':['a.html']}};config.write_text(json.dumps(orig));self.assertTrue(install.register(self.base));after=json.loads(config.read_text());self.assertEqual(after['5'],orig['5']);self.assertEqual(after['4'],install.ENTRY);self.assertTrue(install.register(self.base));self.assertEqual(len(list((self.base/'FIN360_Launcher_Backups').glob('*.json'))),1)
    def test_launcher_custom_conflict(self):
        launch=self.base/'FIN360_Launcher';launch.mkdir();(launch/'modern_gui.py').write_text('# mock');config=launch/'modules.local.json';orig={'4':{'dashboard':['custom.html']}};config.write_text(json.dumps(orig));self.assertFalse(install.register(self.base));self.assertEqual(json.loads(config.read_text()),orig)
    def test_launcher_missing(self):self.assertFalse(install.register(self.base))
if __name__=='__main__':unittest.main()
