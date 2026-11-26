import asyncio
import sys
from datetime import datetime
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from sqlalchemy import select
from app.core.db import LocalSession, create_tables, engine
from app.models.category import Category
from app.models.enums.status import Status
from app.models.product import Product
from app.models.product_attribute import ProductAttribute
from app.models.product_category import ProductCategory
from app.models.product_image import ProductImage


CATEGORIES_DATA = [
    {"name": "Electronics", "description": "Electronic devices and gadgets", "parent": None, "status": Status.Enabled},
    {"name": "Clothing", "description": "Apparel and fashion accessories", "parent": None, "status": Status.Enabled},
    {"name": "Home & Kitchen", "description": "Appliances and home essentials", "parent": None, "status": Status.Enabled},
    {"name": "Archived", "description": "Discontinued or archived items", "parent": None, "status": Status.Disabled},

    {"name": "Smartphones", "description": "Mobile phones and phablets", "parent": "Electronics", "status": Status.Enabled},
    {"name": "Laptops", "description": "Notebooks and portable computers", "parent": "Electronics", "status": Status.Enabled},
    {"name": "Accessories", "description": "Tech accessories and peripherals", "parent": "Electronics", "status": Status.Enabled},
    {"name": "Men's Clothing", "description": "Clothing for men", "parent": "Clothing", "status": Status.Enabled},
    {"name": "Women's Clothing", "description": "Clothing for women", "parent": "Clothing", "status": Status.Enabled},
    {"name": "Kitchen Appliances", "description": "Small and large kitchen appliances", "parent": "Home & Kitchen", "status": Status.Enabled},

    {"name": "Gaming Laptops", "description": "High performance gaming laptops", "parent": "Laptops", "status": Status.Enabled},
    {"name": "Ultrabooks", "description": "Slim and lightweight laptops", "parent": "Laptops", "status": Status.Enabled},
    {"name": "Cases & Covers", "description": "Protective cases and covers", "parent": "Accessories", "status": Status.Enabled},
]

PRODUCTS_DATA = [
    {
        "name": "Apple iPhone 15 Pro",
        "description": "Flagship Apple smartphone with Titanium design and A17 Pro chip.",
        "price": 999.00,
        "model": "A2848",
        "manufacturer_id": 1,
        "rating": 4.9,
        "viewed": 1540,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1695048133142-1a20484d2569",
        "categories": ["Electronics", "Smartphones"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1695048133142-1a20484d2569", "sort_order": 1},
            {"image_url": "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5", "sort_order": 2},
        ],
        "attributes": [
            {"group_name": "Performance", "name": "Processor", "value": "A17 Pro", "sort_order": 1},
            {"group_name": "Performance", "name": "RAM", "value": "8 GB", "sort_order": 2},
            {"group_name": "Storage", "name": "Internal Storage", "value": "256 GB", "sort_order": 3},
            {"group_name": "Display", "name": "Screen Size", "value": "6.1 inches OLED", "sort_order": 4},
        ]
    },
    {
        "name": "Samsung Galaxy S24 Ultra",
        "description": "Premium Android smartphone with Galaxy AI and S-Pen.",
        "price": 1199.99,
        "model": "SM-S928B",
        "manufacturer_id": 2,
        "rating": 4.8,
        "viewed": 1320,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c",
        "categories": ["Electronics", "Smartphones"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Performance", "name": "Processor", "value": "Snapdragon 8 Gen 3", "sort_order": 1},
            {"group_name": "Performance", "name": "RAM", "value": "12 GB", "sort_order": 2},
            {"group_name": "Storage", "name": "Internal Storage", "value": "512 GB", "sort_order": 3},
            {"group_name": "Camera", "name": "Main Sensor", "value": "200 MP", "sort_order": 4},
        ]
    },
    {
        "name": "Google Pixel 8",
        "description": "Google smartphone with advanced computational photography.",
        "price": 699.00,
        "model": "G9BQD",
        "manufacturer_id": 3,
        "rating": 4.7,
        "viewed": 870,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1598327105666-5b89351aff97",
        "categories": ["Electronics", "Smartphones"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1598327105666-5b89351aff97", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Performance", "name": "Processor", "value": "Google Tensor G3", "sort_order": 1},
            {"group_name": "Display", "name": "Screen Size", "value": "6.2 inches Actua Display", "sort_order": 2},
        ]
    },
    {
        "name": "Apple MacBook Pro 16 M3 Max",
        "description": "Pro laptop for developers, 3D artists, and creative pros.",
        "price": 2499.00,
        "model": "MBP16-M3M",
        "manufacturer_id": 1,
        "rating": 5.0,
        "viewed": 2100,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8",
        "categories": ["Electronics", "Laptops", "Ultrabooks"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Hardware", "name": "Chip", "value": "Apple M3 Max (16-core)", "sort_order": 1},
            {"group_name": "Hardware", "name": "Unified Memory", "value": "36 GB", "sort_order": 2},
            {"group_name": "Hardware", "name": "SSD", "value": "1 TB", "sort_order": 3},
        ]
    },
    {
        "name": "Dell XPS 15 9530",
        "description": "High-end Windows ultrabook with OLED InfinityEdge display.",
        "price": 1799.00,
        "model": "XPS15-9530",
        "manufacturer_id": 4,
        "rating": 4.6,
        "viewed": 950,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1593642632823-8f785ba67e45",
        "categories": ["Electronics", "Laptops", "Ultrabooks"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1593642632823-8f785ba67e45", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Hardware", "name": "CPU", "value": "Intel Core i7-13700H", "sort_order": 1},
            {"group_name": "Hardware", "name": "GPU", "value": "NVIDIA RTX 4060", "sort_order": 2},
        ]
    },
    {
        "name": "ASUS ROG Zephyrus G14",
        "description": "Compact and powerful gaming laptop with AMD Ryzen 9.",
        "price": 1599.00,
        "model": "GA403UI",
        "manufacturer_id": 5,
        "rating": 4.8,
        "viewed": 1400,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1603302576837-37561b2e2302",
        "categories": ["Electronics", "Laptops", "Gaming Laptops"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1603302576837-37561b2e2302", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Gaming", "name": "Display Refresh Rate", "value": "165 Hz ROG Nebula", "sort_order": 1},
            {"group_name": "Gaming", "name": "GPU", "value": "NVIDIA GeForce RTX 4070", "sort_order": 2},
        ]
    },
    {
        "name": "Lenovo ThinkPad X1 Carbon Gen 11",
        "description": "The quintessential business ultrabook with carbon fiber body.",
        "price": 1450.00,
        "model": "X1C-G11",
        "manufacturer_id": 6,
        "rating": 4.7,
        "viewed": 670,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed",
        "categories": ["Electronics", "Laptops", "Ultrabooks"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Build", "name": "Weight", "value": "1.12 kg", "sort_order": 1},
            {"group_name": "Build", "name": "Battery Life", "value": "Up to 14 hours", "sort_order": 2},
        ]
    },
    {
        "name": "Sony WH-1000XM5 Wireless Headphones",
        "description": "Industry-leading noise cancelling wireless headphones with Auto NC Optimizer.",
        "price": 399.00,
        "model": "WH1000XM5",
        "manufacturer_id": 7,
        "rating": 4.9,
        "viewed": 3200,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e",
        "categories": ["Electronics", "Accessories"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Audio", "name": "Driver", "value": "30mm Precision Driver", "sort_order": 1},
            {"group_name": "Audio", "name": "Battery Life", "value": "30 Hours with ANC", "sort_order": 2},
        ]
    },
    {
        "name": "Premium Leather Phone Case",
        "description": "Handcrafted genuine leather case with MagSafe support.",
        "price": 29.99,
        "model": "LC-IP15",
        "manufacturer_id": 8,
        "rating": 4.4,
        "viewed": 420,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb",
        "categories": ["Electronics", "Accessories", "Cases & Covers"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Material", "name": "Outer Material", "value": "Full Grain Italian Leather", "sort_order": 1},
            {"group_name": "Feature", "name": "MagSafe Compatible", "value": "Yes", "sort_order": 2},
        ]
    },
    {
        "name": "USB-C GaN Fast Charger 65W",
        "description": "Dual USB-C and USB-A compact gallium nitride wall adapter.",
        "price": 35.50,
        "model": "GAN-65W",
        "manufacturer_id": 8,
        "rating": 4.8,
        "viewed": 890,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1583863788434-e58a36330cf0",
        "categories": ["Electronics", "Accessories"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1583863788434-e58a36330cf0", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Power", "name": "Max Output", "value": "65W Power Delivery", "sort_order": 1},
            {"group_name": "Ports", "name": "Port Count", "value": "2x USB-C, 1x USB-A", "sort_order": 2},
        ]
    },
    {
        "name": "Men's Classic Wool Coat",
        "description": "Tailored double-breasted overcoat crafted from fine wool blend.",
        "price": 180.00,
        "model": "MWC-BLK",
        "manufacturer_id": 9,
        "rating": 4.5,
        "viewed": 310,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6",
        "categories": ["Clothing", "Men's Clothing"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Material", "name": "Fabric", "value": "80% Wool, 20% Cashmere", "sort_order": 1},
            {"group_name": "Fit", "name": "Style", "value": "Regular Fit Double Breasted", "sort_order": 2},
        ]
    },
    {
        "name": "Men's Slim Fit Denim Jeans",
        "description": "Classic five-pocket stretch cotton denim jeans in deep indigo wash.",
        "price": 59.99,
        "model": "MDJ-IND",
        "manufacturer_id": 9,
        "rating": 4.3,
        "viewed": 550,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1542272604-780c96856592",
        "categories": ["Clothing", "Men's Clothing"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1542272604-780c96856592", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Material", "name": "Cotton", "value": "98% Organic Cotton, 2% Elastane", "sort_order": 1},
        ]
    },
    {
        "name": "Women's Summer Floral Dress",
        "description": "Lightweight breathable midi dress with vibrant botanical print.",
        "price": 75.00,
        "model": "WFD-SUM",
        "manufacturer_id": 10,
        "rating": 4.7,
        "viewed": 680,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1572804013309-59a88b7e92f1",
        "categories": ["Clothing", "Women's Clothing"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1572804013309-59a88b7e92f1", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Style", "name": "Length", "value": "Midi", "sort_order": 1},
        ]
    },
    {
        "name": "Women's Silk Button Blouse",
        "description": "Elegantly draped mulberry silk blouse suitable for office and evening wear.",
        "price": 95.00,
        "model": "WSB-WHT",
        "manufacturer_id": 10,
        "rating": 4.6,
        "viewed": 420,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1551803091-e20673f15770",
        "categories": ["Clothing", "Women's Clothing"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1551803091-e20673f15770", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Material", "name": "Silk", "value": "100% Mulberry Silk", "sort_order": 1},
        ]
    },
    {
        "name": "Barista Touch Espresso Machine",
        "description": "Automated touchscreen espresso machine with built-in conical burr grinder.",
        "price": 499.00,
        "model": "BES880BSS",
        "manufacturer_id": 11,
        "rating": 4.9,
        "viewed": 1890,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1517668808822-9ebb02f2a0e6",
        "categories": ["Home & Kitchen", "Kitchen Appliances"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1517668808822-9ebb02f2a0e6", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Brewing", "name": "Pump Pressure", "value": "15 Bar Italian Pump", "sort_order": 1},
            {"group_name": "Brewing", "name": "Grinder", "value": "Integrated Stainless Steel Conical Burr", "sort_order": 2},
        ]
    },
    {
        "name": "High-Speed Countertop Blender 1200W",
        "description": "Pro-grade blender for smoothies, soups, and crushing ice in seconds.",
        "price": 89.99,
        "model": "HBL-1200",
        "manufacturer_id": 11,
        "rating": 4.5,
        "viewed": 720,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1570222094114-d054a817e56b",
        "categories": ["Home & Kitchen", "Kitchen Appliances"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1570222094114-d054a817e56b", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Power", "name": "Motor Power", "value": "1200W Peak Power", "sort_order": 1},
        ]
    },
    {
        "name": "Smart Digital Air Fryer XL 5.8QT",
        "description": "Healthy oil-less cooking with 8 one-touch cooking presets and digital display.",
        "price": 129.99,
        "model": "AF-580",
        "manufacturer_id": 11,
        "rating": 4.8,
        "viewed": 1640,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1584269600464-37b1b58a9fe7",
        "categories": ["Home & Kitchen", "Kitchen Appliances"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1584269600464-37b1b58a9fe7", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Capacity", "name": "Basket Size", "value": "5.8 Quarts (5.5 L)", "sort_order": 1},
        ]
    },
    {
        "name": "Legacy Smartphone 3G (Discontinued)",
        "description": "Vintage 3G phone kept for museum and archival testing.",
        "price": 49.00,
        "model": "LEGACY-3G",
        "manufacturer_id": 1,
        "rating": 3.0,
        "viewed": 85,
        "status": Status.Disabled,
        "image_url": "https://images.unsplash.com/photo-1567581935884-3349723552ca",
        "categories": ["Electronics", "Archived"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1567581935884-3349723552ca", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Network", "name": "Supported Bands", "value": "GSM 900 / 1800", "sort_order": 1},
        ]
    },
    {
        "name": "Prototype Laptop Alpha 01",
        "description": "Experimental pre-production prototype notebook. Not for sale.",
        "price": 2999.00,
        "model": "PROTO-A01",
        "manufacturer_id": 5,
        "rating": 0.0,
        "viewed": 12,
        "status": Status.Disabled,
        "image_url": "https://images.unsplash.com/photo-1525547719571-a2d4ac8945e2",
        "categories": ["Electronics", "Laptops"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1525547719571-a2d4ac8945e2", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Status", "name": "Availability", "value": "Internal Test Only", "sort_order": 1},
        ]
    },
    {
        "name": "Vintage Tube Radio 1965",
        "description": "Decorative vintage vacuum tube radio receiver.",
        "price": 150.00,
        "model": "VTR-1965",
        "manufacturer_id": 7,
        "rating": 4.1,
        "viewed": 220,
        "status": Status.Disabled,
        "image_url": "https://images.unsplash.com/photo-1545454675-3531b543be5d",
        "categories": ["Archived"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1545454675-3531b543be5d", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Type", "name": "Tuner", "value": "AM/SW Analog Tube", "sort_order": 1},
        ]
    },
    {
        "name": "Ergonomic Wireless Gaming Mouse",
        "description": "Ultra-lightweight wireless mouse with 26K DPI optical sensor.",
        "price": 69.99,
        "model": "EGM-26K",
        "manufacturer_id": 5,
        "rating": 4.7,
        "viewed": 1120,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46",
        "categories": ["Electronics", "Accessories"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Sensor", "name": "Resolution", "value": "26000 DPI Optical", "sort_order": 1},
            {"group_name": "Battery", "name": "Battery Life", "value": "80 Hours", "sort_order": 2},
        ]
    },
    {
        "name": "Custom Mechanical Keyboard RGB",
        "description": "Hot-swappable 75% mechanical keyboard with factory-lubed switches.",
        "price": 119.00,
        "model": "MK-75RGB",
        "manufacturer_id": 5,
        "rating": 4.9,
        "viewed": 1780,
        "status": Status.Enabled,
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3",
        "categories": ["Electronics", "Accessories"],
        "images": [
            {"image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3", "sort_order": 1},
        ],
        "attributes": [
            {"group_name": "Switches", "name": "Switch Type", "value": "Linear Gateron Yellow", "sort_order": 1},
            {"group_name": "Connectivity", "name": "Modes", "value": "Bluetooth 5.1 / 2.4Ghz / USB-C", "sort_order": 2},
        ]
    }
]


async def seed_data():
    print("=" * 60)
    print("Starting database seeding...")
    print("=" * 60)

    await create_tables()

    async with LocalSession() as session:
        print("\n[1/3] Seeding Categories...")
        category_cache: dict[str, int] = {}

        existing_cats = await session.execute(select(Category))
        for cat in existing_cats.scalars().all():
            category_cache[cat.name] = cat.id

        now = datetime.now()

        for cat_data in CATEGORIES_DATA:
            name = cat_data["name"]
            if name in category_cache:
                print(f"  - Category '{name}' already exists (ID: {category_cache[name]}), skipping insert.")
                continue

            parent_id = None
            if cat_data["parent"]:
                parent_id = category_cache.get(cat_data["parent"])

            new_cat = Category(
                name=name,
                description=cat_data["description"],
                parent_category_id=parent_id,
                status=cat_data["status"],
                seo_keyword=name.lower().replace(" ", "-"),
                meta_title=f"Buy {name} Online",
                meta_description=f"Browse our collection of {name}.",
                meta_keywords=f"{name.lower()}, shop, catalog",
                date_added=now,
                date_modified=now
            )
            session.add(new_cat)
            await session.flush()
            category_cache[name] = new_cat.id
            print(f"  + Created Category '{name}' (ID: {new_cat.id}, Parent ID: {parent_id})")

        await session.commit()
        print(f"  Total Categories ready: {len(category_cache)}")

        print("\n[2/3] Seeding Products...")
        existing_prods = await session.execute(select(Product.product_id, Product.name))
        existing_prod_map = {row.name: row.product_id for row in existing_prods.all()}

        created_count = 0
        skipped_count = 0

        for prod_info in PRODUCTS_DATA:
            prod_name = prod_info["name"]

            if prod_name in existing_prod_map:
                skipped_count += 1
                prod_id = existing_prod_map[prod_name]
                print(f"  - Product '{prod_name}' already exists (ID: {prod_id}), checking links...")
            else:
                new_prod = Product(
                    name=prod_name,
                    description=prod_info["description"],
                    seo_keyword=prod_name.lower().replace(" ", "-")[:100],
                    meta_title=prod_name[:100],
                    meta_description=prod_info["description"][:255],
                    meta_keywords=f"{prod_name.lower()}, buy, price",
                    image_url=prod_info["image_url"],
                    status=prod_info["status"],
                    date_added=now,
                    date_modified=now,
                    price=prod_info["price"],
                    model=prod_info["model"],
                    manufacturer_id=prod_info["manufacturer_id"],
                    rating=prod_info["rating"],
                    viewed=prod_info["viewed"]
                )
                session.add(new_prod)
                await session.flush()
                prod_id = new_prod.product_id
                existing_prod_map[prod_name] = prod_id
                created_count += 1
                print(f"  + Created Product '{prod_name}' (ID: {prod_id}, Price: ${prod_info['price']}, Status: {prod_info['status'].name})")

            existing_links_res = await session.execute(
                select(ProductCategory.category_id).where(ProductCategory.product_id == prod_id)
            )
            linked_category_ids = set(existing_links_res.scalars().all())

            for cat_name in prod_info.get("categories", []):
                cat_id = category_cache.get(cat_name)
                if cat_id and cat_id not in linked_category_ids:
                    session.add(ProductCategory(product_id=prod_id, category_id=cat_id))
                    linked_category_ids.add(cat_id)

            existing_imgs_res = await session.execute(
                select(ProductImage.image_url).where(ProductImage.product_id == prod_id)
            )
            existing_img_urls = set(existing_imgs_res.scalars().all())

            for img_info in prod_info.get("images", []):
                if img_info["image_url"] not in existing_img_urls:
                    session.add(ProductImage(
                        product_id=prod_id,
                        image_url=img_info["image_url"],
                        sort_order=img_info.get("sort_order", 0)
                    ))
                    existing_img_urls.add(img_info["image_url"])

            existing_attrs_res = await session.execute(
                select(ProductAttribute.name).where(ProductAttribute.product_id == prod_id)
            )
            existing_attr_names = set(existing_attrs_res.scalars().all())

            for attr_info in prod_info.get("attributes", []):
                if attr_info["name"] not in existing_attr_names:
                    session.add(ProductAttribute(
                        product_id=prod_id,
                        group_name=attr_info.get("group_name"),
                        name=attr_info["name"],
                        value=attr_info["value"],
                        sort_order=attr_info.get("sort_order", 0)
                    ))
                    existing_attr_names.add(attr_info["name"])

        await session.commit()
        print(f"\n[3/3] Seeding completed: {created_count} products created, {skipped_count} skipped/updated.")
        print("=" * 60)
        print("Demo database is ready for testing!")
        print("=" * 60)

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_data())
