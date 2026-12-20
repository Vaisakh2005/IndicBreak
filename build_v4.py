import json
g = "Glossary: onnara = one and a half (1.5); randara = two and a half (2.5); moothathu = older; ilayathu = younger; manikkoor = hour; vegam = speed; ethra = how many; laksham = lakh = 100000 (give money answers in rupees, not in lakh)."
rows = [r for r in json.load(open("fixloop_v3.json", encoding="utf-8")) if r["l"] == "mlr_m2"]
for r in rows:
    r["l"] = "mlr_m3"
    r["q"] = g + "\n\n" + r["q"].split("\n\n", 1)[1]
json.dump(rows, open("fixloop_v4.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(rows))