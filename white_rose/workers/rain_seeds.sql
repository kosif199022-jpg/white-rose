WITH RECURSIVE drops(i, state) AS (
  VALUES(0, 1 + __SEED__ % 2147483646)
  UNION ALL
  SELECT i+1, (48271 * state) % 2147483647 FROM drops WHERE i<23
), coords AS (
  SELECT i, 4 + 7*i + state%7 AS x, 5 + (state/13)%284 AS y,
         6 + (state/107)%20 AS len FROM drops
)
SELECT printf('#bfe0ee 0.65 %.3f %.3f %d %d %d %d',
              i*0.028, i*0.028+0.26, x,y,x-2,y+len)
FROM coords ORDER BY i;
