from collections import defaultdict

from app.models.category import Category

def build_category_tree(categories: list[Category]) -> list[dict]:
    children = defaultdict(list)
    category_map = {}

    for category in categories:
        category_map[category.id] = category
        parent_id = category.parent_category_id or 0
        children[parent_id].append(category)

    for parent_id in children:
        children[parent_id].sort(key = lambda x: x.id)

    result = []
    visited = set()

    def traverse(category: Category, parent_path: str = ""):
        category_id = category.id

        if category_id in visited:
            raise ValueError(f"Circular reference detected for category ID {category_id}")

        visited.add(category_id)
        full_path = f"{parent_path} > {category.name}" if parent_path else category.name

        result.append({
            "id": category.id,
            "name": full_path,
            "status": category.status,
            "origin": category.name
        })

        for child in children[category_id]:
            traverse(child, full_path)

    for root in children[0]:
        traverse(root)

    if len(visited) != len(category_map):
        raise ValueError("Hierarchy is not a valid tree. Some categories are not connected to the root.")
    
    return result