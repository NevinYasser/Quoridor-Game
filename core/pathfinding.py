from math import inf

from .constants import EDGES


class PathFinder:
    """Each search reuses the same buffers. Consume the parent chain immediately."""

    def __init__(self):
        self.visited = [0] * 81
        self.dist = [0] * 81
        self.parent = [-1] * 81
        self.queue = [0] * 81
        self.token = 0

    def shortest_path(self, blocked, start_idx, goal_row):
        self.token += 1
        token = self.token
        seen, dist, parent, queue = self.visited, self.dist, self.parent, self.queue
        head, tail = 0, 1
        queue[0] = start_idx
        seen[start_idx] = token
        dist[start_idx] = 0
        parent[start_idx] = -1
        while head < tail:
            i = queue[head]
            head += 1
            if i // 9 == goal_row:
                return dist[i], i, parent
            mask = blocked[i]
            for j, bit in EDGES[i]:
                if seen[j] != token and not mask & bit:
                    seen[j] = token
                    parent[j] = i
                    dist[j] = dist[i] + 1
                    queue[tail] = j
                    tail += 1
        return inf, -1, None
