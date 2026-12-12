# ---------------------------------------------------------------- 書き出し
order = [sid for sid, _ in S]
assert len(order) == 31, len(order)
for sid, html in S:
    open(os.path.join(OUT, 'slides', sid + '.html'), 'w').write(html)
sections = {
    's1': ('前回からのつながり、今日の問い', 'cover'), 's2': ('温度のものさし', 'kelvin'), 's3': ('なぜ冷やすのか', 'stairs'),
    's4': ('ガスで冷やす 4K冷凍機', 'fridge-stages'), 's5': ('希釈冷凍機の原理', 'two-helium'), 's6': ('冷やす力と配線の壁', 'cooling-power'),
    's7': ('ヘリウム3とヘリウム4', 'he3-supply'), 's8': ('冷やし方の新しい道', 'adiabatic'), 's9': ('まとめ', 'summary')}
deck = {'v': 5, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T00:00:00Z'}, 'lists': 'css', 'format': {'v': 1, 'shared': ['project/deck.css']},
        'title': '量子コンピュータを冷やす技術', 'cover': 'cover', 'order': order,
        'sections': {k: {'description': v[0], 'start': v[1]} for k, v in sections.items()},
        'faces': {'noto-sans-jp': {'family': 'Noto Sans JP', 'href': 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap'},
                  'inter': {'family': 'Inter', 'href': 'https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap'}}, 'designSystems': []}
json.dump(deck, open(os.path.join(OUT, 'deck.json'), 'w'), ensure_ascii=False, indent=2)
print(len(order), 'slides')
