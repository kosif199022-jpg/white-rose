;; Original White Rose study. Print one validated stroke per leaf.
(local args _G.arg)
(local seed (tonumber (. args 1)))
(assert (and seed (>= seed 0)) "numeric seed required")
(local shades ["#4d827a" "#8ac9b5" "#dbc291" "#75a8a4"])
(for [i 0 11]
  (let [u (/ i 11)
        side (if (= (% i 2) 0) 1 -1)
        x (+ 90 (* 11 (math.sin (+ (* 2.8 u) (/ (% seed 31) 19)))))
        y (+ 246 (* -15 i))
        wing (+ 20 (% (+ seed (* i 7)) 24))
        color (. shades (+ 1 (% (+ seed i) 4)))
        t0 (* 0.038 i)]
    (io.write (string.format "%s 1.7 %.4f %.4f" color t0 (+ t0 0.40)))
    (for [j 0 11]
      (let [v (/ j 11)
            dx (* side wing (math.sin (* math.pi v)))
            dy (* -33 v)]
        (io.write (string.format " %.6f %.6f" (+ x dx) (+ y dy)))))
    (io.write "\n")))
