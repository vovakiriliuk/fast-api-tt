import json
import os
import sys
import urllib.request
import urllib.error

BASE_URL = os.environ.get("TEST_BASE_URL", "http://localhost:8000/api")

passed = 0
failed = 0

def log_test(name, success, detail=""):
    global passed, failed
    if success:
        passed += 1
        print(f" [PASS] {name}")
    else:
        failed += 1
        print(f" [FAIL] {name}: {detail}")

def request(method, path, body=None, expected_status=None):
    if path == "/health" or path == "/../health":
        url = BASE_URL.replace("/api", "") + "/health"
    elif path.startswith("/"):
        url = f"{BASE_URL}{path}"
    else:
        url = f"{BASE_URL}/{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            code = resp.status
            content = resp.read().decode("utf-8")
            res_json = json.loads(content) if content else {}
            return code, res_json
    except urllib.error.HTTPError as e:
        content = e.read().decode("utf-8")
        try:
            res_json = json.loads(content)
        except Exception:
            res_json = {"raw": content}
        return e.code, res_json
    except Exception as e:
        return 0, {"error": str(e)}

def run_all_tests():
    print("=" * 70)
    print("Running Full FastAPI Product & Category API Test Suite")
    print("=" * 70)

    code, res = request("GET", "/health")
    log_test("GET /health -> 200 and status ok", code == 200 and res.get("status") == "ok", str(res))

    code, res = request("GET", "/category?page=1&limit=15&sort_by=tree&sort_order=asc")
    log_test("GET /category -> 200 with items array", code == 200 and "items" in res and res.get("total", 0) > 0)

    code, res = request("GET", "/category?status=0")
    items = res.get("items", [])
    all_zero = len(items) > 0 and all(i.get("status") == 0 for i in items)
    log_test("GET /category?status=0 -> filter status 0 works", code == 200 and all_zero, f"Count: {len(items)}")

    code, res = request("POST", "/category", {
        "name": "Temp Test Category",
        "description": "For testing",
        "status": 1
    })
    test_cat_id = res.get("id")
    log_test("POST /category -> 201 Created", code == 201 and test_cat_id is not None, str(res))

    code, res = request("GET", f"/category/{test_cat_id}")
    log_test("GET /category/{id} -> 200 matches ID", code == 200 and res.get("id") == test_cat_id)

    code, res = request("PATCH", f"/category/{test_cat_id}", {"name": "Temp Test Category Updated"})
    log_test("PATCH /category/{id} -> 200 updated name", code == 200 and res.get("name") == "Temp Test Category Updated")

    code, res = request("GET", "/product?page=1&limit=5")
    items = res.get("items", [])
    has_keys = len(items) > 0 and all("product_id" in x and "name" in x and "category_path" in x and "price" in x for x in items)
    log_test("GET /product?page=1&limit=5 -> 200 with product_id, name, category_path, price", code == 200 and len(items) == 5 and has_keys)

    code, res = request("GET", "/product?status=0")
    items = res.get("items", [])
    log_test("GET /product?status=0 -> 200 returns disabled products", code == 200 and len(items) >= 3, f"Count: {len(items)}")

    code, res = request("GET", "/product?price_from=100&price_to=500")
    items = res.get("items", [])
    valid_range = len(items) > 0 and all(100 <= x["price"] <= 500 for x in items)
    log_test("GET /product?price_from=100&price_to=500 -> correct price filtering", code == 200 and valid_range)

    code, res_asc = request("GET", "/product?sort_by=name&sort_order=asc&limit=10")
    code2, res_desc = request("GET", "/product?sort_by=name&sort_order=desc&limit=10")
    names_asc = [x["name"] for x in res_asc.get("items", [])]
    names_desc = [x["name"] for x in res_desc.get("items", [])]
    log_test("Sorting by name (ASC vs DESC)", code == 200 and code2 == 200 and names_asc[0] != names_desc[0], f"First asc: {names_asc[0]}, First desc: {names_desc[0]}")

    code, res_price_asc = request("GET", "/product?sort_by=price&sort_order=asc&limit=10")
    code, res_price_desc = request("GET", "/product?sort_by=price&sort_order=desc&limit=10")
    prices_asc = [x["price"] for x in res_price_asc.get("items", [])]
    prices_desc = [x["price"] for x in res_price_desc.get("items", [])]
    log_test("Sorting by price (ASC vs DESC)", prices_asc == sorted(prices_asc) and prices_desc == sorted(prices_desc, reverse=True))

    code, res_cat_sort = request("GET", "/product?sort_by=category&sort_order=asc&limit=10")
    log_test("Sorting by category -> 200", code == 200 and len(res_cat_sort.get("items", [])) > 0)

    code, res = request("POST", "/product", {
        "name": "Automated Test Smartphone",
        "description": "Test description",
        "price": 799.99,
        "model": "TEST-SM-1",
        "status": 0,
        "categories": [test_cat_id],
        "attributes": [
            {"group_name": "General", "name": "Color", "value": "Midnight Blue", "sort_order": 1}
        ],
        "images": [
            {"image_url": "https://example.com/test_phone.png", "sort_order": 1}
        ]
    })
    test_prod_id = res.get("product_id")
    log_test("POST /product -> 201 Created with relations and default status 0", 
             code == 201 and test_prod_id is not None and res.get("status") == 0 and len(res.get("categories", [])) == 1,
             str(res))

    code, res = request("GET", f"/product/{test_prod_id}")
    categories = res.get("categories", [])
    attributes = res.get("attributes", [])
    images = res.get("images", [])
    stores = res.get("stores", None)
    has_cat_name = len(categories) > 0 and "name" in categories[0]
    log_test("GET /product/{id} -> 200 with full details, category names, attributes, images, stores", 
             code == 200 and has_cat_name and len(attributes) == 1 and len(images) == 1 and isinstance(stores, list))

    old_date_added = res.get("date_added")
    code, res = request("PATCH", f"/product/{test_prod_id}", {
        "price": 849.50,
        "product_id": 99999,
        "date_added": "2000-01-01T00:00:00"
    })
    log_test("PATCH /product/{id} -> 200 single field updated, product_id & date_added immutable",
             code == 200 and res.get("price") == 849.50 and res.get("product_id") == test_prod_id and res.get("date_added") == old_date_added)

    code, res = request("POST", f"/product/{test_prod_id}/image", {
        "image_url": "https://example.com/phone_angle2.png",
        "sort_order": 2
    })
    img_id = res.get("product_image_id")
    log_test("POST /product/{id}/image -> 201 Created image", code == 201 and img_id is not None)

    code, res = request("GET", f"/product/{test_prod_id}/image/{img_id}")
    log_test("GET /product/{id}/image/{img_id} -> 200", code == 200 and res.get("product_image_id") == img_id)

    code, res = request("PATCH", f"/product/{test_prod_id}/image/{img_id}", {"sort_order": 5})
    log_test("PATCH /product/{id}/image/{img_id} -> 200 updated sort_order", code == 200 and res.get("sort_order") == 5)

    code, res = request("DELETE", f"/product/{test_prod_id}/image/{img_id}")
    log_test("DELETE /product/{id}/image/{img_id} -> 200", code == 200)

    code, res = request("POST", f"/product/{test_prod_id}/category", {"category_id": 3})
    prod_cat_id = res.get("product_category_id")
    log_test("POST /product/{id}/category -> 201 Category linked with name and path", 
             code == 201 and prod_cat_id is not None and "name" in res and "path" in res)

    code, res = request("POST", f"/product/{test_prod_id}/category", {"category_id": 3})
    log_test("POST /product/{id}/category -> 400 Duplicate link prevention", code == 400, str(res))

    code, res = request("GET", f"/product/{test_prod_id}/category/{prod_cat_id}")
    log_test("GET /product/{id}/category/{prod_cat_id} -> 200", code == 200 and res.get("category_id") == 3)

    code, res = request("DELETE", f"/product/{test_prod_id}/category/{prod_cat_id}")
    log_test("DELETE /product/{id}/category/{prod_cat_id} -> 200", code == 200)

    code, res = request("POST", f"/product/{test_prod_id}/attribute", {
        "group_name": "Battery",
        "name": "Capacity",
        "value": "5000 mAh",
        "sort_order": 10
    })
    attr_id = res.get("product_attribute_id")
    log_test("POST /product/{id}/attribute -> 201 Created attribute", code == 201 and attr_id is not None)

    code, res = request("GET", f"/product/{test_prod_id}/attribute/{attr_id}")
    log_test("GET /product/{id}/attribute/{attr_id} -> 200", code == 200 and res.get("product_attribute_id") == attr_id)

    code, res = request("PATCH", f"/product/{test_prod_id}/attribute/{attr_id}", {"value": "5200 mAh"})
    log_test("PATCH /product/{id}/attribute/{attr_id} -> 200 updated value", code == 200 and res.get("value") == "5200 mAh")

    code, res = request("DELETE", f"/product/{test_prod_id}/attribute/{attr_id}")
    log_test("DELETE /product/{id}/attribute/{attr_id} -> 200", code == 200)

    code, res = request("GET", f"/product/{test_prod_id}/store")
    log_test("GET /product/{id}/store -> 200 returns [] (Store schema support check)", code == 200 and res == [])

    code, res = request("GET", f"/product/{test_prod_id}/store/99")
    log_test("GET /product/{id}/store/99 -> 404 store not found in schema", code == 404)

    code, res = request("GET", "/product/999999")
    log_test("GET /product/999999 -> 404 Not Found", code == 404)

    code, res = request("POST", "/product", {"description": "No name", "price": 100})
    log_test("POST /product missing name -> 422 Unprocessable Entity", code == 422)

    code, res = request("POST", "/product", {"name": "Invalid Price", "price": -50.0})
    log_test("POST /product negative price -> 422 Unprocessable Entity", code == 422)

    code, res = request("POST", "/product", {"name": "Invalid Cat", "categories": [999999]})
    log_test("POST /product non-existent category -> 404 Not Found", code == 404)

    code, res = request("DELETE", f"/product/{test_prod_id}")
    log_test("DELETE /product/{id} -> 200 Product deleted", code == 200)

    code, res = request("GET", f"/product/{test_prod_id}")
    log_test("GET deleted product -> 404", code == 404)

    code, res = request("DELETE", f"/category/{test_cat_id}")
    log_test("DELETE /category/{id} -> 200 Category deleted", code == 200)

    print("=" * 70)
    print(f"Results: {passed} PASSED, {failed} FAILED")
    print("=" * 70)

    if failed > 0:
        sys.exit(1)

if __name__ == "__main__":
    run_all_tests()
