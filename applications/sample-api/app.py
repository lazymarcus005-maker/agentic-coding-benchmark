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
