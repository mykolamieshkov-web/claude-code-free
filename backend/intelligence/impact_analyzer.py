from collections import deque

def analyze_change_impact(graph, target):
    target = str(target).replace("\\", "/").removeprefix("./")
    module_to_path = {}
    for item in graph.get("modules", []):
        if isinstance(item, dict):
            name = item.get("module") or item.get("name") or item.get("module_name")
            path = item.get("path") or item.get("file") or item.get("relative_path")
            if name:
                module_to_path[str(name)] = str(path or str(name).replace(".", "/") + ".py")
    path_to_module = {path: name for name, path in module_to_path.items()}
    target_module = target if target in module_to_path else path_to_module.get(target)
    if target_module is None:
        target_module = target[:-3].replace("/", ".") if target.endswith(".py") else target
    reverse = {}
    for edge in graph.get("dependencies", []):
        if isinstance(edge, dict):
            source, dependency = edge.get("source"), edge.get("target")
        elif isinstance(edge, (list, tuple)) and len(edge) >= 2:
            source, dependency = edge[0], edge[1]
        else:
            continue
        if source and dependency:
            reverse.setdefault(str(dependency), set()).add(str(source))
    direct = sorted(reverse.get(target_module, set()))
    seen, queue = set(direct), deque(direct)
    while queue:
        current = queue.popleft()
        for dependent in reverse.get(current, set()):
            if dependent != target_module and dependent not in seen:
                seen.add(dependent)
                queue.append(dependent)
    return {"target": target, "resolved_module": target_module, "direct_dependents": direct, "transitive_dependents": sorted(seen - set(direct)), "affected_modules": sorted(seen), "impact_count": len(seen), "note": "Static dependency graph only; runtime and dynamic imports may be absent."}
