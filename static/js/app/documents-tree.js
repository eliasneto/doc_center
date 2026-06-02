(function () {
  var tree = document.querySelector('[data-module="dc-doc-tree"]');

  if (!tree) {
    return;
  }

  var detailTitle = document.querySelector('[data-tree-detail-title]');
  var detailKind = document.querySelector('[data-tree-detail-kind]');
  var detailCaption = document.querySelector('[data-tree-detail-caption]');
  var detailMeta = document.querySelector('[data-tree-detail-meta]');
  var detailStatus = document.querySelector('[data-tree-detail-status]');
  var detailCount = document.querySelector('[data-tree-detail-count]');

  function getDirectChildList(node) {
    if (!node) {
      return null;
    }

    for (var index = 0; index < node.children.length; index += 1) {
      var child = node.children[index];

      if (child.classList && child.classList.contains('dc-doc-tree__children')) {
        return child;
      }
    }

    return null;
  }

  function getOwnToggle(node) {
    if (!node) {
      return null;
    }

    var row = null;

    for (var index = 0; index < node.children.length; index += 1) {
      var child = node.children[index];

      if (child.classList && child.classList.contains('dc-doc-tree__row')) {
        row = child;
        break;
      }
    }

    if (!row) {
      return null;
    }

    return row.querySelector('[data-tree-toggle]');
  }

  function readNodeData(node) {
    return {
      title: node.getAttribute('data-node-title') || 'Item',
      kind: node.getAttribute('data-node-kind') || 'item',
      caption: node.getAttribute('data-node-caption') || 'Sem detalhe adicional',
      status: node.getAttribute('data-node-status') || 'Em navegacao',
      meta: node.getAttribute('data-node-meta') || 'Selecione um ramo para ver mais contexto.',
      count: node.getAttribute('data-node-count') || '-',
    };
  }

  function updateDetail(node) {
    var data = readNodeData(node);

    if (detailTitle) {
      detailTitle.textContent = data.title;
    }

    if (detailKind) {
      detailKind.textContent = data.kind;
    }

    if (detailCaption) {
      detailCaption.textContent = data.caption;
    }

    if (detailMeta) {
      detailMeta.textContent = data.meta;
    }

    if (detailStatus) {
      detailStatus.textContent = data.status;
    }

    if (detailCount) {
      detailCount.textContent = data.count;
    }
  }

  function setBranchExpanded(node, shouldExpand) {
    var toggle = getOwnToggle(node);
    var childList = getDirectChildList(node);

    if (!toggle || !childList) {
      return;
    }

    toggle.setAttribute('aria-expanded', shouldExpand ? 'true' : 'false');

    if (shouldExpand) {
      childList.hidden = false;
      childList.removeAttribute('hidden');
      childList.style.display = 'grid';
      return;
    }

    childList.hidden = true;
    childList.setAttribute('hidden', '');
    childList.style.display = 'none';
  }

  function isBranchExpanded(node) {
    var toggle = getOwnToggle(node);

    return !!toggle && toggle.getAttribute('aria-expanded') === 'true';
  }

  function toggleBranch(node) {
    setBranchExpanded(node, !isBranchExpanded(node));
  }

  function syncBranchState(node) {
    var toggle = getOwnToggle(node);
    var childList = getDirectChildList(node);

    if (!toggle || !childList) {
      return;
    }

    setBranchExpanded(node, toggle.getAttribute('aria-expanded') === 'true');
  }

  tree.addEventListener('click', function (event) {
    var toggle = event.target.closest('[data-tree-toggle]');

    if (toggle) {
      var branchNode = toggle.closest('[data-tree-node]');
      event.preventDefault();
      toggleBranch(branchNode);

      return;
    }

    var select = event.target.closest('[data-tree-select]');

    if (!select) {
      return;
    }

    var selectedNode = select.closest('[data-tree-node]');

    if (!selectedNode) {
      return;
    }

    // Navegar para o leitor público ao clicar em documento
    var detailUrl = select.getAttribute('data-detail-url');
    if (detailUrl) {
      window.location.href = detailUrl;
      return;
    }

    tree.querySelectorAll('.dc-doc-tree__node.is-selected').forEach(function (node) {
      node.classList.remove('is-selected');
    });

    selectedNode.classList.add('is-selected');
    updateDetail(selectedNode);

    if (selectedNode.classList.contains('has-children')) {
      event.preventDefault();
      toggleBranch(selectedNode);
    }
  });

  var initialNode = tree.querySelector('.dc-doc-tree__node.is-selected') || tree.querySelector('[data-tree-node]');

  tree.querySelectorAll('.dc-doc-tree__node.has-children').forEach(function (node) {
    syncBranchState(node);
  });

  if (initialNode) {
    updateDetail(initialNode);
  }
})();
