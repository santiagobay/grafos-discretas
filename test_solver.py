import time

R = [15, 24, 19, 42, 16, 15, 15, 24]
C = [22, 24, 19, 15, 32, 20, 55, 36]
n = 8

def _pairs_for(target):
    pairs = set()
    for a in range(1, target):
        pairs.add((a, target - a))
    for a in range(1, target + 1):
        if a * a > target * 100:
            break
        if target % a == 0:
            pairs.add((a, target // a))
    return list(pairs)

def solve():
    print("Pairs per row:")
    row_pairs = []
    for r in R:
        rp = _pairs_for(r)
        row_pairs.append(rp)
        print(f"Target {r}: {len(rp)} pairs: {rp[:3]}...")
        
    print("\nSolving using exact constraint logic...")
    col_cnt = [0] * n
    col_need = [None] * n
    grid = [[None]*n for _ in range(n)]
    
    def _second_vals(first, target):
        res = set()
        if target - first >= 1: res.add(target - first)
        if first > 0 and target % first == 0: res.add(target // first)
        return res
        
    calls = [0]
    
    def bt(r):
        calls[0] += 1
        if r == n:
            return all(c == 2 for c in col_cnt)
            
        avail = [c for c in range(n) if col_cnt[c] < 2]
        if len(avail) < 2: return False
        
        # Heuristic: try to place where we have tight constraints first, or just go left to right
        for (a, b) in row_pairs[r]:
            for (v1, v2) in ([(a, b), (b, a)] if a != b else [(a, b)]):
                for i in range(len(avail)):
                    c1 = avail[i]
                    if col_need[c1] is not None and v1 not in col_need[c1]: continue
                    for j in range(i+1, len(avail)):
                        c2 = avail[j]
                        if col_need[c2] is not None and v2 not in col_need[c2]: continue
                        
                        # Apply
                        sv = (col_cnt[c1], col_need[c1], col_cnt[c2], col_need[c2])
                        grid[r][c1] = v1
                        grid[r][c2] = v2
                        col_cnt[c1] += 1
                        col_cnt[c2] += 1
                        col_need[c1] = _second_vals(v1, C[c1]) if col_cnt[c1] == 1 else set()
                        col_need[c2] = _second_vals(v2, C[c2]) if col_cnt[c2] == 1 else set()
                        
                        dead = (col_cnt[c1] == 1 and not col_need[c1]) or (col_cnt[c2] == 1 and not col_need[c2])
                        
                        if not dead and bt(r+1):
                            return True
                            
                        # Undo
                        grid[r][c1] = None
                        grid[r][c2] = None
                        col_cnt[c1], col_need[c1], col_cnt[c2], col_need[c2] = sv
                        
        return False

    t0 = time.time()
    res = bt(0)
    print(f"Solved: {res} in {time.time()-t0:.2f}s, calls: {calls[0]}")
    if res:
        for row in grid:
            print(["_" if x is None else str(x) for x in row])

solve()
