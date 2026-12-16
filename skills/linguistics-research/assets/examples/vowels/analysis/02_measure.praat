Read from file: "../data/vowels.TextGrid"
count = Get number of intervals: 1
writeFileLine: "../output/intervals.csv", "token,duration_ms"
for i to count
    token$ = Get label of interval: 1, i
    start = Get start time of interval: 1, i
    finish = Get end time of interval: 1, i
    appendFileLine: "../output/intervals.csv", token$, ",", fixed$((finish - start) * 1000, 6)
endfor
