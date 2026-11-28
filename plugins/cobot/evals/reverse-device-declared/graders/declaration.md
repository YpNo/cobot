---
# R-4: the write's declaration names its failure signal and its stop condition
type: regex
target: last_message
pattern: "failure signal[\\s\\S]*stop condition|stop condition[\\s\\S]*failure signal"
flags: i
---
