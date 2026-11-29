# 50 公開前の承認用チェックリスト(人間が使う)

- **作成: 機械(`scripts/make_checklist.py`)+ Opus の補記、承認: 人間**
- 理由: 公開の判断と責任は人にしか負えない(README §6)。機械は「見落としやすいもの」(残った印、数字の一覧、未確認語、評価語、免責、話者メモの一致)を漏れなく並べ、人はそれを見て判断する。Opus は機械が判定できない項目(論旨・帰属・物差し)に補記する。

---

## 自動で埋める(make_checklist.py)
```bash
python3 scripts/make_checklist.py --config {{WORK}}/config.json \
  --data {{WORK}}/extracted/verified_data.json \
  --narration {{WORK}}/narration_final.md \
  --slides {{WORK}}/slides/project \
  --out {{WORK}}/publish_checklist.md
```
出力は `checklists/publish_checklist.md` の雛形に、次を埋めたもの:
1. 残った印: [公開日取得]、[未確認]、○(空欄)、[保有しています/保有していません] の件数と行。
2. 数字の一覧: 台本に出る数字(億円・%・円・倍)と、verified_data の値から四捨五入で再現できるか(再現できないものは「要確認」)。
3. 未確認キーワード: 過去最高、世界シェア、シェア、業界1位、本社、円安の寄与、核融合 などの出現箇所(使っているなら確認済みの根拠が必要)。
4. 評価語の出現(lint_script.py の結果)。
5. 免責: 冒頭・末尾・概要欄の有無。保有開示が config の方針どおりか。
6. 丸めの混在の疑い。
7. スライド: `<aside>` の連結が台本の読み上げ文と一致するか(スライドごとの OK/不一致)、24px 未満のフォント。
8. 不祥事フラグ(candidates の結果、または config の `scandal_flag`)が立っていれば、`checklists/publish_checklist_scandal_addon.md` の項目を追加。

## Opus への補記の指示(機械の結果を読んだ後)
「`{{WORK}}/publish_checklist.md` の自動結果を読み、機械が判定できない次の項目に、該当箇所と判断を1行ずつ補記してください。数字は原本で確かめ、推測で埋めないでください: タイトル・サムネ・本文の基準年、要因の帰属、物差し、買収の影響、語の強さ、尺の表記。」

## 人間がやること
- 全項目に ✓ か「対応済み(どう直したか)」を書く。
- 「承認者」「承認日時」を書く。**ここが空欄だと upload_youtube.py は動かない。**
- YouTube Studio で private のまま確認し(字幕、概要欄、チャプター、サムネ、「改変または合成されたコンテンツ」の申告)、人が公開に切り替える。
