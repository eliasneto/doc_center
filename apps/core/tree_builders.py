"""
tree_builders.py — construtores de árvore reutilizáveis.

Usados por documents, forms e training para montar a estrutura:
    Setor → Pasta → Subpasta → Item (documento / formulário / treinamento)
"""

from apps.accounts.models import Sector
from apps.taxonomy.models import DocumentFolder


def build_children_by_parent_id(all_folders):
    """Indexa pastas por parent_id para construção recursiva eficiente."""
    index = {}
    for folder in all_folders:
        pid = folder.parent_id
        if pid not in index:
            index[pid] = []
        index[pid].append(folder)
    return index


def build_folder_subtree(folder, children_by_parent_id, items_by_folder_id, node_builder):
    """
    Constrói recursivamente o nó de uma pasta e todos os seus filhos.
    Retorna None se a pasta não tiver itens visíveis (incluindo em subpastas).
    """
    children = []

    for child in children_by_parent_id.get(folder.pk, []):
        if not child.is_active:
            continue
        child_node = build_folder_subtree(child, children_by_parent_id, items_by_folder_id, node_builder)
        if child_node and child_node["children"]:
            children.append(child_node)

    for item in items_by_folder_id.get(folder.pk, []):
        children.append(node_builder(item))

    if not children:
        return None

    item_count = len(items_by_folder_id.get(folder.pk, []))
    return {
        "key": f"folder-{folder.pk}",
        "kind": "pasta",
        "title": folder.name,
        "caption": "Pasta raiz" if folder.parent_id is None else "Subpasta",
        "status": "",
        "meta": f"{item_count} item{'ns' if item_count != 1 else ''}",
        "count": str(len(children)),
        "expanded": False,
        "children": children,
    }


def build_sector_tree(all_sectors, all_items, all_folders, node_builder, sector_key_prefix="sector"):
    """
    Constrói a árvore completa: Setor → Pasta → Item.

    Args:
        all_sectors: lista de Sector ativos
        all_items: lista de items (Document/Form/Training) com sector_id e folder_id
        all_folders: lista de DocumentFolder ativos
        node_builder: função que recebe um item e retorna um nó da árvore
        sector_key_prefix: prefixo para a chave do nó de setor

    Returns:
        lista de nós de setor prontos para o template
    """
    children_by_parent_id = build_children_by_parent_id(all_folders)

    # Agrupa itens por sector_id
    items_by_sector_id = {}
    for item in all_items:
        sid = item.sector_id
        if sid not in items_by_sector_id:
            items_by_sector_id[sid] = []
        items_by_sector_id[sid].append(item)

    nodes = []

    for sector in all_sectors:
        sector_items = items_by_sector_id.get(sector.pk, [])
        if not sector_items:
            continue

        # Agrupa itens do setor por folder_id
        items_by_folder_id = {}
        for item in sector_items:
            fid = item.folder_id
            if fid not in items_by_folder_id:
                items_by_folder_id[fid] = []
            items_by_folder_id[fid].append(item)

        sector_children = []

        # Pastas raiz com itens neste setor
        for folder in children_by_parent_id.get(None, []):
            if not folder.is_active:
                continue
            node = build_folder_subtree(folder, children_by_parent_id, items_by_folder_id, node_builder)
            if node:
                sector_children.append(node)

        # Itens diretamente no setor (sem pasta)
        for item in items_by_folder_id.get(None, []):
            sector_children.append(node_builder(item))

        if sector_children:
            nodes.append({
                "key": f"{sector_key_prefix}-{sector.pk}",
                "kind": "setor",
                "title": sector.name,
                "caption": "Setor",
                "status": "",
                "meta": f"{len(sector_items)} item{'ns' if len(sector_items) != 1 else ''}",
                "count": str(len(sector_children)),
                "expanded": False,
                "children": sector_children,
            })

    # Itens sem setor
    unsectored = items_by_sector_id.get(None, [])
    if unsectored:
        items_by_folder_id = {}
        for item in unsectored:
            fid = item.folder_id
            if fid not in items_by_folder_id:
                items_by_folder_id[fid] = []
            items_by_folder_id[fid].append(item)

        unsectored_children = []
        for folder in children_by_parent_id.get(None, []):
            if not folder.is_active:
                continue
            node = build_folder_subtree(folder, children_by_parent_id, items_by_folder_id, node_builder)
            if node:
                unsectored_children.append(node)
        for item in items_by_folder_id.get(None, []):
            unsectored_children.append(node_builder(item))

        if unsectored_children:
            nodes.append({
                "key": f"{sector_key_prefix}-unclassified",
                "kind": "setor",
                "title": "Sem setor",
                "caption": "Itens sem setor definido",
                "status": "",
                "meta": f"{len(unsectored)} item{'ns' if len(unsectored) != 1 else ''}",
                "count": str(len(unsectored_children)),
                "expanded": False,
                "children": unsectored_children,
            })

    return nodes
