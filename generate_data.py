"""Step 1: Generate a realistic Amazon-style sales dataset (replace with Kaggle CSV if you have one)."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
N = 8000
catalog = {
 "Electronics": [("Wireless Earbuds",1999),("Smart Watch",3499),("Bluetooth Speaker",2499),("Power Bank",1299),("USB Cable",299)],
 "Home & Kitchen": [("Air Fryer",5499),("Mixer Grinder",3299),("Water Bottle",499),("Non-stick Pan",1199),("LED Bulb Pack",399)],
 "Fashion": [("Running Shoes",2799),("Men's T-Shirt",599),("Women's Kurti",899),("Backpack",1299),("Sunglasses",999)],
 "Books": [("Python Handbook",699),("Data Science Guide",899),("Self-help Bestseller",349),("Fiction Novel",299)],
 "Beauty": [("Face Wash",249),("Moisturizer",449),("Hair Serum",599),("Perfume",1499)],
 "Sports": [("Yoga Mat",799),("Dumbbell Set",2199),("Cricket Bat",1899),("Skipping Rope",199)],
}
brands = ["Amazon Basics","boAt","Samsung","Prestige","Puma","Nivea","Noise","Philips","Wildcraft","Generic"]
cities = {"Pune":"Maharashtra","Mumbai":"Maharashtra","Nagpur":"Maharashtra","Delhi":"Delhi","Bengaluru":"Karnataka",
          "Hyderabad":"Telangana","Chennai":"Tamil Nadu","Kolkata":"West Bengal","Ahmedabad":"Gujarat","Jaipur":"Rajasthan"}
rows=[]; pid={}
i=1
for c,items in catalog.items():
    for n,p in items: pid[n]=(f"P{i:03d}",c,p); i+=1
names=list(pid)
dates=pd.date_range("2024-01-01","2025-12-31")
w=np.array([1.3 if d.month in (10,11,12) else 1.0 for d in dates]); w/=w.sum()
for k in range(N):
    n=rng.choice(names); p_id,cat,base=pid[n]
    price=round(base*rng.uniform(0.9,1.1),2)
    disc=int(rng.choice([0,5,10,15,20,30,40,50],p=[.1,.1,.2,.2,.2,.1,.07,.03]))
    city=rng.choice(list(cities))
    rows.append(dict(order_id=f"ORD{100000+k}",order_date=rng.choice(dates),product_id=p_id,product_name=n,category=cat,
        brand=rng.choice(brands),list_price=price,discount_pct=disc,quantity=int(rng.choice([1,2,3,4],p=[.65,.2,.1,.05])),
        rating=round(float(np.clip(rng.normal(4.1,0.6),1,5)),1),customer_id=f"C{rng.integers(1,2500):04d}",
        city=city,state=cities[city],payment_method=rng.choice(["UPI","Credit Card","Debit Card","COD","Net Banking"],p=[.38,.22,.15,.18,.07]),
        order_status=rng.choice(["Delivered","Returned","Cancelled"],p=[.88,.07,.05])))
df=pd.DataFrame(rows)
# inject some dirt for the cleaning step
df.loc[rng.choice(N,120,replace=False),"rating"]=np.nan
df=pd.concat([df,df.sample(40,random_state=1)])  # duplicates
df.to_csv("data/amazon_sales_raw.csv",index=False)
print("Raw rows:",len(df))
