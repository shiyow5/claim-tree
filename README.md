# claim-tree

分析レポートの主張を「問い→答え→主張→根拠・前提」の樹形図に整理する、Claude Codeのスキルです。根拠から主張が導けているか、レポートに書かれていない前提が無いかを、レビューを頼む前に書き手が自分で確かめるために使います。

A Claude Code skill that restructures an analysis report into a claim tree (question → answer → claims → evidence and premises) and flags premises the report leaves unstated. Japanese only.

## 中身

```
skills/claim-tree/
  SKILL.md                スキル本体（守ること、手順、出力、落とし穴）
  references/
    format.md             樹形図の書式と書き分け
    checklist.md          樹形図ができたあとの点検の項目
    example.md            架空のレポートでの見本
  scripts/check_tree.py   形の点検（主張ごとの根拠と前提の数、※の数）
  tests/                  点検スクリプトのテスト（pytest）
```

## 入れ方

```bash
git clone https://github.com/shiyow5/claim-tree.git ~/claim-tree
ln -s ~/claim-tree/skills/claim-tree ~/.claude/skills/claim-tree
```

Claude Codeで「このレポートの主張を樹形図に整理して」のように頼むと使われます。

## 樹形図の形

```
【問い】リサーチクエスチョン
【答え】レポートの結論
│
├─〔前提〕主張から結論を導くための条件（成り立てば、〜とみなせる）※
├─ A1 主張
│   ├─ 根拠：主張を直接支える数値（節）
│   └─〔前提〕根拠からA1を導くための条件（成り立てば、〜とみなせる）
└─ A2 主張
    └─ …
※：レポートに明記がなく、補った内容
```

前提には「成り立てば根拠から主張を導ける条件」だけを書き、手法を選んだ理由や指標の限界は入れません。詳しい書式は [format.md](skills/claim-tree/references/format.md)、見本は [example.md](skills/claim-tree/references/example.md) にあります。

## 点検スクリプト

Python 3.10以上で動きます。外部のライブラリは使いません。

```bash
python3 skills/claim-tree/scripts/check_tree.py 樹形図.md
python3 -m pytest -q skills/claim-tree/tests
```

形（主張ごとに根拠と前提があるか、※がいくつあるか）だけを数えます。根拠が主張を直接支えているかなどの中身は、[checklist.md](skills/claim-tree/references/checklist.md) の項目で確かめます。

## ライセンス

MIT
