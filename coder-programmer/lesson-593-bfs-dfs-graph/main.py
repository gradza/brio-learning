"""Lesson 593 — BFS dan DFS pada graph 7 kota (adjacency list)."""
from collections import deque

GRAPH = {
    "Jakarta": ["Bandung", "Bogor"],
    "Bandung": ["Jakarta", "Semarang", "Yogyakarta"],
    "Bogor": ["Jakarta", "Sukabumi"],
    "Semarang": ["Bandung", "Surabaya"],
    "Yogyakarta": ["Bandung", "Surabaya"],
    "Surabaya": ["Semarang", "Yogyakarta"],
    "Sukabumi": ["Bogor"],
}


def bfs(graph, start):
    """Kunjungi lapis demi lapis memakai Queue (FIFO)."""
    visited = {start}
    order = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def dfs(graph, start):
    """Kunjungi sedalam mungkin dulu (rekursi = stack implisit)."""
    visited = set()
    order = []

    def visit(node):
        visited.add(node)
        order.append(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                visit(neighbor)

    visit(start)
    return order


if __name__ == "__main__":
    hasil_bfs = bfs(GRAPH, "Jakarta")
    hasil_dfs = dfs(GRAPH, "Jakarta")
    print("Graph 7 kota:", ", ".join(GRAPH))
    print("BFS dari Jakarta:", " -> ".join(hasil_bfs))
    print("DFS dari Jakarta:", " -> ".join(hasil_dfs))
    print(
        "Mengapa berbeda: BFS memakai queue sehingga semua tetangga "
        "sejarak sama dikunjungi dulu (lapis demi lapis), sedangkan DFS "
        "menyelam mengikuti satu jalur sampai ujung sebelum mundur."
    )

    # Kedua algoritma mengunjungi semua 7 kota tepat sekali.
    assert len(GRAPH) == 7
    assert sorted(hasil_bfs) == sorted(GRAPH) and len(hasil_bfs) == 7
    assert sorted(hasil_dfs) == sorted(GRAPH) and len(hasil_dfs) == 7
    # BFS lapis demi lapis: Bogor (jarak 1) sebelum Semarang (jarak 2),
    # dan Surabaya (jarak 3) paling akhir.
    assert hasil_bfs == ["Jakarta", "Bandung", "Bogor", "Semarang",
                         "Yogyakarta", "Sukabumi", "Surabaya"]
    assert hasil_bfs.index("Bogor") < hasil_bfs.index("Semarang")
    assert hasil_bfs[-1] == "Surabaya"
    # DFS mendalam: Surabaya (jarak 3 lewat Bandung-Semarang) dicapai
    # sebelum Bogor yang baru dikunjungi setelah jalur pertama habis.
    assert hasil_dfs == ["Jakarta", "Bandung", "Semarang", "Surabaya",
                         "Yogyakarta", "Bogor", "Sukabumi"]
    assert hasil_dfs.index("Surabaya") < hasil_dfs.index("Bogor")
    assert hasil_bfs != hasil_dfs
    print("PASS lesson 593: BFS lapis demi lapis, DFS mendalam, 7 kota tuntas.")
