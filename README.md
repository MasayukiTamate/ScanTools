# Kindle Screenshot Tool

Kindle App（PC版）のページを自動的にスクリーンショットして、PDFに結合するツールです。

## 機能

- 複数のKindleウィンドウから自動検出・選択
- 指定したページ数を自動スクロールしながら連続スクリーンショット
- **自動終了検出**: 本の最後まで自動的に検出してスクリーンショット（`--auto-end`オプション）
- 取得した画像を自動的に1つのPDFに結合
- 進捗表示とエラーハンドリング

## セットアップ

### 必要な環境

- Python 3.7以上
- Windows OS
- Kindle App（PC版）がインストールされていること

### インストール

1. リポジトリをクローンまたはダウンロード

2. 依存関係をインストール:
```bash
pip install -r requirements.txt
```

## 使用方法

### 基本的な使い方

1. **Kindle Appを起動**し、読みたい本を開く

2. コマンドを実行:
```bash
python kindle_screenshot.py
```

- 複数のKindleウィンドウがある場合、番号を選択できます
- **デフォルトでは最初のページから最後まで自動的にキャプチャ**し、`kindle_output`フォルダに保存されます
- 指定したページ数のみキャプチャしたい場合は`-n`オプションを使用します

### デフォルト動作

デフォルトでは、**最初のページから最後まで自動的にキャプチャ**します。

**終了条件:**
- 同じページが3回連続で表示された場合
- スクロールができなくなった場合
- 最大ページ数（デフォルト: 10,000ページ）に達した場合

### 指定ページ数のみキャプチャ

`-n`オプションを使用すると、指定したページ数のみキャプチャします:

```bash
python kindle_screenshot.py -n 20
```

### オプション

```bash
python kindle_screenshot.py [オプション]
```

#### 主なオプション

- `-n, --pages N`: キャプチャするページ数（デフォルト: 10）
- `--auto-end`: 本の最後まで自動検出してキャプチャ（同じページが3回続くか、スクロールできなくなったら終了）
- `--from-start`: 最初のページに移動してからキャプチャを開始（`--auto-end`や`-n`と組み合わせ可能）
- `--max-pages N`: `--auto-end`使用時の最大ページ数（デフォルト: 10000）
- `-o, --output DIR`: 出力ディレクトリ名（デフォルト: kindle_output）
- `--pdf-name NAME`: 出力PDFファイル名（デフォルト: kindle_book.pdf）
- `--scroll-type TYPE`: スクロール方法（`pagedown` または `scroll`、デフォルト: pagedown）
- `--wait-time SECONDS`: スクロール後の待機時間（秒、デフォルト: 1.0）
- `--skip-images`: 個別画像を保存せず、PDFのみ作成

#### 使用例

```bash
# デフォルト: 最初のページから最後まで自動キャプチャ
python kindle_screenshot.py

# 20ページをキャプチャ（現在の位置から）
python kindle_screenshot.py -n 20

# 最初のページから20ページをキャプチャ
python kindle_screenshot.py --from-start -n 20

# 自動キャプチャ（最大5000ページまで）
python kindle_screenshot.py --max-pages 5000

# 現在の位置から最後まで自動キャプチャ（最初に戻らない）
# 注: -nを指定せず、--from-startを指定しない場合は、デフォルトで最初から開始されます
# 現在位置から開始するには、--auto-endのみを明示的に指定する必要がありますが、
# 現在の実装では-nを指定しない限り、デフォルトで--from-startが有効になります

# カスタム出力フォルダとPDF名を指定
python kindle_screenshot.py -n 15 -o my_book --pdf-name my_kindle_book.pdf

# スクロール速度を調整（待機時間を短く）
python kindle_screenshot.py -n 10 --wait-time 0.5

# 個別画像を保存せずPDFのみ作成
python kindle_screenshot.py -n 10 --skip-images

# 自動キャプチャ + 個別画像を保存せずPDFのみ
python kindle_screenshot.py --auto-end --skip-images
```

## 出力

- **画像ファイル**: `page_0001.png`, `page_0002.png`, ... （`--skip-images`オプション使用時は一時ファイルとして削除）
- **PDFファイル**: 指定したPDF名（デフォルト: `kindle_book.pdf`）

すべてのファイルは指定した出力ディレクトリに保存されます。

## 注意事項

1. **複数のKindleウィンドウ**: 複数のKindleウィンドウが開いている場合、番号を選択して使用するウィンドウを指定できます

2. **スクロール速度**: ページの読み込み時間に応じて`--wait-time`を調整してください。速すぎるとページが完全に読み込まれる前にスクリーンショットが取られる可能性があります

3. **自動終了検出**: `--auto-end`オプション使用時、同じページが3回連続で表示されると終了します。本の最後のページが複数回表示される場合があります

4. **中断**: `Ctrl+C`で中断できます。中断時は、それまでに取得したページがPDFに保存されます

5. **ウィンドウサイズ**: Kindle Appのウィンドウサイズが適切に表示されていることを確認してください

6. **権限**: 一部の環境では管理者権限が必要な場合があります

## トラブルシューティング

### エラー: pywin32 is not installed
```bash
pip install pywin32
```

### エラー: pyautogui is not installed
```bash
pip install pyautogui
```

### エラー: Pillow is not installed
```bash
pip install Pillow
```

### スクリーンショットが正しく取得できない
- Kindle Appのウィンドウが完全に表示されているか確認
- ウィンドウが最小化されていないか確認
- `--wait-time`を増やしてページ読み込みを待つ

### スクロールが機能しない
- `--scroll-type`を`scroll`に変更してみる
- Kindle Appがフォーカスを持っているか確認

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

