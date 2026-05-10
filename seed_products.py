from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["skin_ritual_db"]
products_collection = db["products"]

products_collection.delete_many({})

products = [
    {
        "name": "Beauty of Joseon Glow Serum",
        "brand": "Beauty of Joseon",
        "category": "Сироватка",
        "price": 620,
        "description": "Сироватка з прополісом і ніацинамідом для сяяння шкіри.",
        "in_stock": True,
        "stock_quantity": 12,
        "image": "images/products/glow_serum.png",
        "is_bestseller": True
    },
    {
        "name": "Round Lab Birch Juice Cream",
        "brand": "Round Lab",
        "category": "Крем",
        "price": 780,
        "description": "Зволожувальний крем з березовим соком для відновлення шкіри.",
        "in_stock": True,
        "stock_quantity": 7,
        "image": "images/products/round_lab_cream.png",
        "is_bestseller": False
    },
    {
        "name": "Anua Heartleaf 77 Toner",
        "brand": "Anua",
        "category": "Тонер",
        "price": 690,
        "description": "Заспокійливий тонер з екстрактом хаутюйнії серцелистої.",
        "in_stock": True,
        "stock_quantity": 15,
        "image": "images/products/anua_toner.png",
        "is_bestseller": True
    },
    {
        "name": "SKIN1004 Madagascar Centella Ampoule",
        "brand": "SKIN1004",
        "category": "Сироватка",
        "price": 720,
        "description": "Ампула з центелою для чутливої та подразненої шкіри.",
        "in_stock": False,
        "stock_quantity": 0,
        "image": "images/products/skin1004_ampoule.png",
        "is_bestseller": False
    },
    {
        "name": "Beauty of Joseon Relief Sun SPF50+",
        "brand": "Beauty of Joseon",
        "category": "SPF",
        "price": 590,
        "description": "Легкий сонцезахисний крем з рисом і пробіотиками.",
        "in_stock": True,
        "stock_quantity": 20,
        "image": "images/products/boj_spf.png",
        "is_bestseller": True
    },
    {
        "name": "COSRX Low pH Good Morning Gel Cleanser",
        "brand": "COSRX",
        "category": "Очищення",
        "price": 430,
        "description": "М'який гель для вмивання з низьким pH для щоденного очищення.",
        "in_stock": True,
        "stock_quantity": 9,
        "image": "images/products/cosrx_cleanser.png",
        "is_bestseller": True
    },
    {
        "name": "Torriden Dive-In Mask",
        "brand": "Torriden",
        "category": "Маска",
        "price": 95,
        "description": "Тканинна маска з гіалуроновою кислотою для глибокого зволоження.",
        "in_stock": True,
        "stock_quantity": 30,
        "image": "images/products/torriden_mask.png",
        "is_bestseller": False
    },
    {
        "name": "Dr. Althea 345 Relief Cream",
        "brand": "Dr. Althea",
        "category": "Крем",
        "price": 850,
        "description": "Відновлювальний крем для проблемної та чутливої шкіри.",
        "in_stock": False,
        "stock_quantity": 0,
        "image": "images/products/dr_althea_cream.png",
        "is_bestseller": False
    },
    {
        "name": "Isntree Hyaluronic Acid Watery Sun Gel",
        "brand": "Isntree",
        "category": "SPF",
        "price": 610,
        "description": "Зволожувальний сонцезахисний гель з гіалуроновою кислотою.",
        "in_stock": True,
        "stock_quantity": 14,
        "image": "images/products/isntree_spf.png",
        "is_bestseller": True
    },
    {
        "name": "Laneige Lip Sleeping Mask",
        "brand": "Laneige",
        "category": "Маска",
        "price": 540,
        "description": "Нічна маска для губ, яка пом'якшує та відновлює суху шкіру губ.",
        "in_stock": True,
        "stock_quantity": 11,
        "image": "images/products/laneige_lip_mask.png",
        "is_bestseller": False
    },
    {
        "name": "Anua Heartleaf Pore Control Cleansing Oil",
        "brand": "Anua",
        "category": "Очищення",
        "price": 760,
        "description": "Гідрофільна олія для очищення пор, зняття макіяжу та SPF.",
        "in_stock": True,
        "stock_quantity": 16,
        "image": "images/products/anua_cleansing_oil.png",
        "is_bestseller": True
    },
    {
        "name": "Beauty of Joseon Dynasty Cream",
        "brand": "Beauty of Joseon",
        "category": "Крем",
        "price": 790,
        "description": "Живильний крем для зволоження, сяяння та підтримки бар'єру шкіри.",
        "in_stock": True,
        "stock_quantity": 10,
        "image": "images/products/boj_dynasty_cream.png",
        "is_bestseller": False
    },
    {
        "name": "Medicube Zero Pore Pad 2.0",
        "brand": "Medicube",
        "category": "Тонер",
        "price": 890,
        "description": "Пілінг-педи для очищення пор, вирівнювання текстури та свіжості шкіри.",
        "in_stock": True,
        "stock_quantity": 8,
        "image": "images/products/medicube_pore_pad.png",
        "is_bestseller": False
    },
    {
        "name": "Round Lab 1025 Dokdo Toner",
        "brand": "Round Lab",
        "category": "Тонер",
        "price": 650,
        "description": "Зволожувальний тонер для м'якого очищення та підтримки балансу шкіри.",
        "in_stock": True,
        "stock_quantity": 18,
        "image": "images/products/round_lab_dokdo_toner.png",
        "is_bestseller": False
    },
    {
        "name": "Some By Mi AHA BHA PHA 30 Days Miracle Serum",
        "brand": "Some By Mi",
        "category": "Сироватка",
        "price": 740,
        "description": "Сироватка з кислотами для проблемної шкіри, пор та нерівного тону.",
        "in_stock": True,
        "stock_quantity": 13,
        "image": "images/products/somebymi_miracle_serum.png",
        "is_bestseller": False
    },
    {
        "name": "Biodance Bio-Collagen Real Deep Mask",
        "brand": "Biodance",
        "category": "Маска",
        "price": 180,
        "description": "Гідрогелева колагенова маска для зволоження, пружності та сяяння шкіри.",
        "in_stock": True,
        "stock_quantity": 24,
        "image": "images/products/biodance_collagen_mask.png",
        "is_bestseller": False
    },
        {
        "name": "Haruharu Wonder Black Rice Moisture Airyfit Sunscreen",
        "brand": "Haruharu Wonder",
        "category": "SPF",
        "price": 690,
        "description": "Легкий сонцезахисний крем з екстрактом чорного рису для щоденного захисту шкіри.",
        "in_stock": True,
        "stock_quantity": 17,
        "image": "images/products/haruharu_spf.png",
        "is_bestseller": False
    },
    {
        "name": "Round Lab 1025 Dokdo Cleanser",
        "brand": "Round Lab",
        "category": "Очищення",
        "price": 520,
        "description": "М'яка пінка для очищення шкіри з морською водою та комфортним фінішем.",
        "in_stock": True,
        "stock_quantity": 19,
        "image": "images/products/round_lab_dokdo_cleanser.png",
        "is_bestseller": False
    }
]

products_collection.insert_many(products)

print("у базі")
print(f"Кільк: {len(products)}")