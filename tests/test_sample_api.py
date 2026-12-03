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


    def test_bug_010(self):
        self.assertEqual(api.normalize_phone("081-234 5678"),"0812345678")

    def test_bug_011(self):
        self.assertFalse(api.is_valid_discount(100))

    def test_bug_012(self):
        self.assertEqual(api.safe_product_title({"name":"Keyboard"}),"Keyboard")

    def test_bug_013(self):
        self.assertEqual(api.truncate_description("abcdef",3),"abc")

    def test_bug_014(self):
        self.assertEqual(api.convert_cents_to_dollars(125),1.25)

    def test_bug_015(self):
        self.assertEqual([u["id"] for u in api.filter_active_users([{"id":1,"active":True},{"id":2},{"id":3,"active":False}])],[1])

    def test_bug_038(self):
        self.assertTrue(api.check_order_owner({"owner_id":7},7))

    def test_bug_039(self):
        self.assertTrue(api.enforce_daily_limit(90,10,100))

    def test_bug_040(self):
        self.assertFalse(api.verify_webhook_signature("abc-malicious","abc"))

    def test_bug_075(self):
        api.settle_payment_once.ledger=[]
        api.settle_payment_once("pay-1",100)
        api.settle_payment_once("pay-1",100)
        self.assertEqual(len(api.settle_payment_once.ledger),1)


    def test_bug_016(self):
        self.assertEqual(api.normalize_country_code(" th "),"TH")

    def test_bug_017(self):
        self.assertEqual(api.mask_card_number("1234567890123456"),"************3456")

    def test_bug_018(self):
        self.assertEqual(api.format_currency(12.5),"12.50")

    def test_bug_019(self):
        self.assertFalse(api.parse_boolean_flag("false"))

    def test_bug_020(self):
        self.assertEqual(api.compute_average([1,2]),1.5)

    def test_bug_021(self):
        self.assertEqual(api.clamp_rating(-1),1)

    def test_bug_041(self):
        self.assertFalse(api.can_access_tenant("tenant-abc-evil","tenant-abc"))

    def test_bug_042(self):
        self.assertFalse(api.validate_transfer_currency("USD ","USD"))

    def test_bug_043(self):
        self.assertFalse(api.verify_etag("evil3",3))

    def test_bug_076(self):
        api.process_refund_once.refunds=[]
        api.process_refund_once("refund-1",100)
        api.process_refund_once("refund-1",100)
        self.assertEqual(len(api.process_refund_once.refunds),1)


    def test_bug_022(self):
        self.assertEqual(api.slugify_title("Hello World"),"hello-world")

    def test_bug_023(self):
        self.assertEqual(api.sanitize_tag(" #Python "),"python")

    def test_bug_024(self):
        self.assertEqual(api.compute_tax(12.34,0.075),0.93)

    def test_bug_025(self):
        self.assertTrue(api.is_weekend(7))

    def test_bug_026(self):
        self.assertEqual(api.extract_extension("report.final.pdf"),"pdf")

    def test_bug_027(self):
        self.assertEqual(api.safe_percentage(0,0),0.0)

    def test_bug_044(self):
        self.assertFalse(api.allow_role(["admin-readonly"],"admin"))

    def test_bug_045(self):
        self.assertFalse(api.ensure_positive_quantity(0))

    def test_bug_046(self):
        self.assertFalse(api.check_api_key("AbC123","abc123"))

    def test_bug_077(self):
        api.publish_event_once.events=[]
        api.publish_event_once("evt-1",{"x":1})
        api.publish_event_once("evt-1",{"x":1})
        self.assertEqual(len(api.publish_event_once.events),1)


    def test_bug_028(self):
        self.assertEqual(api.normalize_postal_code(" ab12 "),"AB12")

    def test_bug_029(self):
        self.assertFalse(api.is_valid_page(0))

    def test_bug_030(self):
        self.assertEqual(api.format_customer_reference(12),"CUST-000012")

    def test_bug_047(self):
        self.assertFalse(api.check_transfer_recipient(7,[7]))

    def test_bug_048(self):
        self.assertFalse(api.validate_password_reset_age(160,100,60))

    def test_bug_049(self):
        self.assertFalse(api.can_modify_locked_account(True,True))

    def test_bug_050(self):
        self.assertTrue(api.check_withdrawal_balance(100,100))

    def test_bug_051(self):
        self.assertFalse(api.validate_requested_fields(["email_private"],["email"]))

    def test_bug_052(self):
        self.assertFalse(api.validate_callback_origin("eviltrusted.example","trusted.example"))

    def test_bug_078(self):
        api.record_inventory_adjustment_once.records=[]
        api.record_inventory_adjustment_once("adjust-1",3)
        api.record_inventory_adjustment_once("adjust-1",3)
        self.assertEqual(len(api.record_inventory_adjustment_once.records),1)


    def test_bug_053(self):
        self.assertTrue(api.verify_session_user(7,7))

    def test_bug_054(self):
        self.assertTrue(api.validate_refund_amount(100,100))

    def test_bug_055(self):
        self.assertFalse(api.enforce_max_batch_size(101,100))

    def test_bug_056(self):
        self.assertFalse(api.is_authorized_scope(["payments:read-only"],"payments:read"))

    def test_bug_057(self):
        self.assertFalse(api.validate_account_status("suspended"))

    def test_bug_058(self):
        self.assertFalse(api.is_safe_redirect("https://trusted.example.evil/path","trusted.example"))

    def test_bug_059(self):
        self.assertTrue(api.validate_order_total(50,50))

    def test_bug_060(self):
        self.assertFalse(api.check_resource_version(8,7))

    def test_bug_061(self):
        self.assertFalse(api.can_cancel_order("shipped"))

    def test_bug_062(self):
        self.assertFalse(api.verify_payment_currency("usd","USD"))


    def test_bug_063(self):
        self.assertTrue(api.can_read_private_record(7,7,False))

    def test_bug_064(self):
        self.assertFalse(api.verify_order_state_transition("cancelled","shipped"))

    def test_bug_065(self):
        self.assertTrue(api.validate_billing_period(10,10))

    def test_bug_066(self):
        self.assertFalse(api.validate_csv_column("Email",["email"]))

    def test_bug_067(self):
        self.assertFalse(api.validate_webhook_timestamp(100,110,30))

    def test_bug_068(self):
        self.assertFalse(api.can_access_archived_document(True,"admin"))

    def test_bug_069(self):
        self.assertFalse(api.verify_invoice_total(100,10,100))

    def test_bug_070(self):
        self.assertFalse(api.validate_otp_attempts(5,5))

if __name__=="__main__":
    unittest.main()
