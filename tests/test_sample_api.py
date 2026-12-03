import importlib.util
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location("sample_api",Path(__file__).resolve().parents[1]/"applications/sample-api/app.py")
api=importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)

class BugTests(unittest.TestCase):
    def setUp(self):
        api.BALANCES.update({1:1000,2:100})
        api.INVENTORY.update({"sku-1":5})
        api.PAYMENTS.clear()
        api.ORDERS.clear()
        api.ACCOUNTS[1]={"id":1,"name":"Ada","version":3}

    def test_bug_001(self):
        self.assertEqual(api.get_customer(999)[0],404)

    def test_bug_002(self):
        self.assertEqual(api.normalize_email(" ADA@EXAMPLE.COM "),"ada@example.com")

    def test_bug_003(self):
        self.assertEqual(api.list_products(1,2)[0]["id"],1)

    def test_bug_031(self):
        self.assertEqual(api.transfer(1,2,-50)[0],400)

    def test_bug_032(self):
        self.assertEqual(api.reserve_inventory("sku-1",5)[0],200)

    def test_bug_033(self):
        self.assertEqual(api.authorize_admin(["not-admin"]),403)

    def test_bug_034(self):
        def failed_audit(_): raise RuntimeError("audit unavailable")
        self.assertEqual(api.transfer_with_audit(1,2,100,failed_audit)[0],500)
        self.assertEqual(api.BALANCES[1],1000)
        self.assertEqual(api.BALANCES[2],100)

    def test_bug_071(self):
        api.create_payment("retry-1",100)
        api.create_payment("retry-1",100)
        self.assertEqual(len(api.PAYMENTS),1)

    def test_bug_072(self):
        self.assertEqual(api.update_account(1,2,"Bob")[0],409)

    def test_bug_073(self):
        def failed_payment(_): raise RuntimeError("payment failed")
        self.assertEqual(api.place_order("order-1","sku-1",2,failed_payment)[0],502)
        self.assertEqual(api.INVENTORY["sku-1"],5)

    def test_regression_customer(self):
        self.assertEqual(api.get_customer(1)[1]["name"],"Ada")

    def test_regression_pagination(self):
        self.assertEqual(len(api.list_products(2,2)),2)

    def test_regression_authorization(self):
        self.assertEqual(api.authorize_admin(["admin"]),200)

    def test_regression_payment(self):
        self.assertEqual(api.create_payment("fresh",20)[0],201)

    def test_regression_inventory(self):
        self.assertEqual(api.reserve_inventory("sku-1",2)[0],200)


    def test_bug_004(self):
        self.assertEqual(api.create_customer("Grace")[0],201)

    def test_bug_005(self):
        self.assertEqual(api.find_product("keyboard")["id"],1)

    def test_bug_006(self):
        self.assertEqual(api.parse_page_size(1000),100)

    def test_bug_007(self):
        self.assertEqual(api.sorted_product_ids(),[1,2,3,4])

    def test_bug_008(self):
        self.assertEqual(api.normalize_display_name("  Ada   Lovelace  "),"Ada Lovelace")

    def test_bug_009(self):
        self.assertTrue(api.date_in_range(10,1,10))

    def test_bug_035(self):
        self.assertEqual(api.transfer_zero(1,2,0)[0],400)

    def test_bug_036(self):
        self.assertEqual(api.reserve_unknown_sku("missing",1)[0],404)

    def test_bug_037(self):
        self.assertFalse(api.token_valid(100,100))

    def test_bug_074(self):
        api.create_order_idempotent("retry-order","sku-1")
        api.create_order_idempotent("retry-order","sku-1")
        self.assertEqual(len(api.ORDERS),1)

if __name__=="__main__":
    unittest.main()
