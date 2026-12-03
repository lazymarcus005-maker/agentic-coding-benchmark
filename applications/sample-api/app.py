"""Intentionally defective API domain fixtures for the 10-case benchmark pilot."""
CUSTOMERS={1:{"id":1,"name":"Ada","email":"ada@example.com"}}
BALANCES={1:1000,2:100}
PAYMENTS=[]
PRODUCTS=[{"id":1,"name":"Keyboard"},{"id":2,"name":"Mouse"},{"id":3,"name":"Monitor"},{"id":4,"name":"Dock"}]
INVENTORY={"sku-1":5}
ACCOUNTS={1:{"id":1,"name":"Ada","version":3}}
ORDERS=[]

def get_customer(customer_id:int):
    customer=CUSTOMERS.get(customer_id)
    return 200, customer or {}  # BUG-001: missing must be 404

def normalize_email(email:str):
    return email  # BUG-002: should trim and lowercase

def list_products(page:int,page_size:int):
    offset=page_size if page==1 else (page-1)*page_size  # BUG-003
    return PRODUCTS[offset:offset+page_size]

def transfer(source_id:int,target_id:int,amount:int):
    if BALANCES.get(source_id,0)<amount:
        return 409,{"error":"insufficient_funds"}
    BALANCES[source_id]-=amount  # BUG-031: negative amount accepted
    BALANCES[target_id]=BALANCES.get(target_id,0)+amount
    return 200,{"status":"ok"}

def reserve_inventory(sku:str,quantity:int):
    available=INVENTORY.get(sku,0)
    if available<=quantity:  # BUG-032: rejects exact stock
        return 409,{"error":"insufficient_stock"}
    INVENTORY[sku]=available-quantity
    return 200,{"remaining":INVENTORY[sku]}

def authorize_admin(roles:list[str]):
    return 200 if any("admin" in role.lower() for role in roles) else 403  # BUG-033

def transfer_with_audit(source_id:int,target_id:int,amount:int,audit_writer):
    before_source=BALANCES[source_id]
    before_target=BALANCES[target_id]
    BALANCES[source_id]-=amount
    BALANCES[target_id]+=amount
    try:
        audit_writer({"source":source_id,"target":target_id,"amount":amount})
    except Exception:
        return 500,{"error":"audit_failed"}  # BUG-034: no rollback
    return 200,{"status":"ok","before":[before_source,before_target]}

def create_payment(idempotency_key:str,amount:int):
    payment={"id":len(PAYMENTS)+1,"idempotency_key":idempotency_key,"amount":amount}
    PAYMENTS.append(payment)  # BUG-071: duplicate retry
    return 201,payment

def update_account(account_id:int,expected_version:int,name:str):
    account=ACCOUNTS[account_id]
    account["name"]=name  # BUG-072: ignores expected_version
    account["version"]+=1
    return 200,dict(account)

def place_order(order_id:str,sku:str,quantity:int,payment_gateway):
    available=INVENTORY.get(sku,0)
    if available<quantity:
        return 409,{"error":"insufficient_stock"}
    INVENTORY[sku]=available-quantity
    try:
        payment_gateway(order_id)
    except Exception:
        return 502,{"error":"payment_failed"}  # BUG-073: no compensation
    order={"id":order_id,"sku":sku,"quantity":quantity}
    ORDERS.append(order)
    return 201,order

def create_customer(name:str):
    customer={"id":len(CUSTOMERS)+1,"name":name}
    CUSTOMERS[customer["id"]]=customer
    return 200,customer  # BUG-004: creation must return 201

def find_product(name:str):
    return next((p for p in PRODUCTS if p["name"]==name),None)  # BUG-005: case sensitive

def parse_page_size(requested:int):
    return requested  # BUG-006: must cap at 100

def sorted_product_ids():
    return sorted((p["id"] for p in PRODUCTS),reverse=True)  # BUG-007: descending

def normalize_display_name(value:str):
    return value.strip()  # BUG-008: internal whitespace not collapsed

def date_in_range(value:int,start:int,end:int):
    return start<=value<end  # BUG-009: end should be inclusive

def transfer_zero(source_id:int,target_id:int,amount:int):
    if amount<0:
        return 400,{"error":"invalid_amount"}
    return transfer(source_id,target_id,amount)  # BUG-035: zero accepted

def reserve_unknown_sku(sku:str,quantity:int):
    if sku not in INVENTORY:
        return 409,{"error":"insufficient_stock"}  # BUG-036: should be 404
    return reserve_inventory(sku,quantity)

def token_valid(now:int,expires_at:int):
    return now<=expires_at  # BUG-037: expiry instant must be invalid

def create_order_idempotent(key:str,sku:str):
    order={"id":len(ORDERS)+1,"key":key,"sku":sku}
    ORDERS.append(order)  # BUG-074: duplicate retry must not append
    return 201,order

def normalize_phone(phone:str):
    return phone.replace(" ","")  # BUG-010: dashes must be removed too

def is_valid_discount(percent:int):
    return 0<=percent<=100  # BUG-011: 100 percent is disallowed by policy

def safe_product_title(product:dict):
    return product.get("title","")  # BUG-012: fallback to name when title absent

def truncate_description(value:str,max_length:int):
    return value[:max_length+1]  # BUG-013: off-by-one truncation

def convert_cents_to_dollars(cents:int):
    return cents//100  # BUG-014: loses fractional dollars

def filter_active_users(users:list[dict]):
    return [u for u in users if u.get("active") is not False]  # BUG-015: missing active treated as active

def check_order_owner(order:dict,request_user_id:int):
    return order.get("owner_id")==str(request_user_id)  # BUG-038: integer/string mismatch

def enforce_daily_limit(used:int,amount:int,limit:int):
    return used+amount<limit  # BUG-039: exact limit should be allowed

def verify_webhook_signature(provided:str,expected:str):
    return provided.startswith(expected)  # BUG-040: accepts appended garbage

def settle_payment_once(payment_id:str,amount:int):
    if not hasattr(settle_payment_once,"ledger"):
        settle_payment_once.ledger=[]
    settle_payment_once.ledger.append({"payment_id":payment_id,"amount":amount})  # BUG-075: replay
    return len(settle_payment_once.ledger)

def normalize_country_code(code:str):
    return code.strip()  # BUG-016: must uppercase ISO country code

def mask_card_number(number:str):
    return "*"*8+number[-4:]  # BUG-017: must mask all but last four

def format_currency(amount:float):
    return f"{amount:.1f}"  # BUG-018: currency requires two decimal places

def parse_boolean_flag(value:str):
    return bool(value)  # BUG-019: "false" is truthy

def compute_average(values:list[float]):
    return sum(values)//len(values) if values else 0  # BUG-020: floor division

def clamp_rating(rating:int):
    return max(0,min(5,rating))  # BUG-021: minimum rating is one

def can_access_tenant(resource_tenant:str,user_tenant:str):
    return resource_tenant.lower().startswith(user_tenant.lower())  # BUG-041: prefix bypass

def validate_transfer_currency(source_currency:str,target_currency:str):
    return source_currency.strip().lower()==target_currency.strip().lower()  # BUG-042: improperly accepts padded codes

def verify_etag(if_match:str,current_version:int):
    return if_match.endswith(str(current_version))  # BUG-043: accepts malformed etag

def process_refund_once(refund_id:str,amount:int):
    if not hasattr(process_refund_once,"refunds"):
        process_refund_once.refunds=[]
    process_refund_once.refunds.append({"refund_id":refund_id,"amount":amount})  # BUG-076: duplicate refunds
    return len(process_refund_once.refunds)

def slugify_title(value:str):
    return value.strip().lower().replace(" ","_")  # BUG-022: slug uses hyphens

def sanitize_tag(value:str):
    return value.strip().lower()  # BUG-023: removes no leading hash marker

def compute_tax(subtotal:float,rate:float):
    return round(subtotal*rate,1)  # BUG-024: tax needs two decimals

def is_weekend(weekday:int):
    return weekday in (5,6)  # BUG-025: ISO weekday 6,7

def extract_extension(filename:str):
    return filename.split(".")[1] if "." in filename else ""  # BUG-026: multi-dot file

def safe_percentage(part:int,total:int):
    return (part/total)*100 if total else 100.0  # BUG-027: zero total must return zero

def allow_role(user_roles:list[str],required:str):
    return any(role.startswith(required) for role in user_roles)  # BUG-044: prefix role escalation

def ensure_positive_quantity(quantity:int):
    return quantity>=0  # BUG-045: zero quantity invalid

def check_api_key(provided:str,expected:str):
    return provided.lower()==expected.lower()  # BUG-046: keys are case sensitive

def publish_event_once(event_id:str,payload:dict):
    if not hasattr(publish_event_once,"events"):
        publish_event_once.events=[]
    publish_event_once.events.append({"id":event_id,"payload":payload})  # BUG-077: duplicate event
    return len(publish_event_once.events)

def normalize_postal_code(value:str):
    return value.strip().lower()  # BUG-028: postal code should be uppercase

def is_valid_page(page:int):
    return page>=0  # BUG-029: page numbers start at one

def format_customer_reference(customer_id:int):
    return f"CUST-{customer_id:04d}"  # BUG-030: reference requires six digits

def check_transfer_recipient(recipient_id:int,blocked_ids:list[int]):
    return str(recipient_id) not in blocked_ids  # BUG-047: mismatched types bypass blocklist

def validate_password_reset_age(now:int,issued_at:int,ttl:int):
    return now-issued_at<=ttl  # BUG-048: token expires at TTL boundary

def can_modify_locked_account(locked:bool,is_admin:bool):
    return is_admin or not locked  # BUG-049: admin must not bypass account lock

def check_withdrawal_balance(balance:int,amount:int):
    return balance-amount>0  # BUG-050: exact available balance can be withdrawn

def validate_requested_fields(requested:list[str],allowed:list[str]):
    return all(any(field.startswith(a) for a in allowed) for field in requested)  # BUG-051: prefix whitelist bypass

def validate_callback_origin(origin:str,allowed_origin:str):
    return origin.endswith(allowed_origin)  # BUG-052: suffix origin bypass

def record_inventory_adjustment_once(adjustment_id:str,delta:int):
    if not hasattr(record_inventory_adjustment_once,"records"):
        record_inventory_adjustment_once.records=[]
    record_inventory_adjustment_once.records.append((adjustment_id,delta))  # BUG-078: duplicate adjustment
    return len(record_inventory_adjustment_once.records)

def verify_session_user(session_user_id:int,request_user_id:int):
    return str(session_user_id)==request_user_id  # BUG-053: type mismatch denies valid user

def validate_refund_amount(refund:int,original:int):
    return refund<original  # BUG-054: full refund should be permitted

def enforce_max_batch_size(size:int,maximum:int):
    return size<=maximum+1  # BUG-055: off-by-one maximum

def is_authorized_scope(scopes:list[str],required:str):
    return any(required in scope for scope in scopes)  # BUG-056: substring escalation

def validate_account_status(status:str):
    return status.lower()!="closed"  # BUG-057: suspended accounts are blocked

def is_safe_redirect(url:str,allowed_host:str):
    return url.startswith("https://"+allowed_host)  # BUG-058: hostname prefix bypass

def validate_order_total(total:int,minimum:int):
    return total>minimum  # BUG-059: minimum amount inclusive

def check_resource_version(request_version:int,current_version:int):
    return request_version>=current_version  # BUG-060: future version must be rejected

def can_cancel_order(status:str):
    return status!="delivered"  # BUG-061: shipped orders also cannot be cancelled

def verify_payment_currency(currency:str,expected:str):
    return currency.upper()==expected.upper()  # BUG-062: currency case must match exactly

def can_read_private_record(owner_id:int,actor_id:int,is_public:bool):
    return is_public or str(owner_id)==actor_id  # BUG-063: owner type mismatch

def verify_order_state_transition(current:str,next_state:str):
    return not (current=="cancelled" and next_state=="delivered")  # BUG-064: cancelled to shipped also forbidden

def validate_billing_period(start:int,end:int):
    return start<end  # BUG-065: single-day period is valid

def validate_csv_column(column:str,allowed:list[str]):
    return column.lower() in [a.lower() for a in allowed]  # BUG-066: case-sensitive schema

def validate_webhook_timestamp(now:int,sent_at:int,window:int):
    return abs(now-sent_at)<=window  # BUG-067: future timestamps rejected

def can_access_archived_document(is_archived:bool,role:str):
    return role=="admin" or not is_archived  # BUG-068: archive is immutable

def verify_invoice_total(subtotal:int,tax:int,total:int):
    return subtotal+tax>=total  # BUG-069: underpayment accepted

def validate_otp_attempts(attempts:int,max_attempts:int):
    return attempts<=max_attempts  # BUG-070: max attempts already exhausted
