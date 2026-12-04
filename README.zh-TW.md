# Codex Profile Router

這是一個供 macOS 使用者驗證 Chrome 操作目標的非官方社群專案。你可以在 Codex 說「使用 Work」，讓它先核對 Chrome Profile、操作分頁及 Google 服務當下使用的帳號。OpenAI 與 Google 均未認證或維護本專案。

**v0.1.0 Experimental Preview。** 本專案採 MIT 授權。[English](README.md) · [授權狀態](LICENSE)

## 適用情境

私人與工作 Chrome 視窗可以同時開啟。前景視窗、擴充功能連線，以及 Gmail 正在使用的帳號可能分屬不同身分。每個角色在本機登記一個既有 Profile 目錄、一個可區分的顯示名稱及一個允許的 Google 完整地址。你可以自行命名角色。

> 使用 Work 的 Chrome。請整理驗證分頁，再核對 Drive 目前使用的帳號。核對成功就停在這裡。

Skill 會重新找出符合角色的擴充功能連線，確認指定 Profile 開出的隨機標記，再綁定工作分頁與視窗。進入 Google 服務後，從該服務的帳號控制項核對當前地址。重要寫入前重驗。目標不唯一、分頁被替換、帳號逾期或工具缺少所需能力時，流程停止。

## 安裝及試用

需要 macOS、標準位置的 Chrome 穩定版、兩個既有 Profile、兩邊啟用的官方擴充功能、Python 3.9 以上，以及當次允許指定擴充功能實例的 Codex 原生工具。若目前工具僅能指定 Chrome 家族，請停在能力檢查。[官方介面審查](docs/support-review.md)

1. 在兩個 Profile 分別查看 `chrome://version` 的 Profile Path，並核對顯示名稱。
2. 在 Terminal 執行 `python3 -B skills/browser-profile-selector/scripts/router.py init`。角色、目錄、名稱及帳號只保存在個人電腦。接著執行同一支腳本的 `doctor`。
3. 為每個角色執行 `marker 角色名稱`，要求 Codex 整理該驗證分頁並核對連線。標記有效三分鐘。
4. 執行 `python3 -B scripts/manage.py install --dry-run` 檢視變更。確認後改用 `--apply`，再執行 `python3 -B scripts/manage.py health`。有同名既有 Skill 時，安裝會停止。
5. 開新聊天，以角色名稱提出任務。先跑隨附的合成表單，並分別在兩個 Profile 讀回收據。日常 Dock 入口可自行選裝。[完整安裝方式](docs/installation.md) · [回退與解除安裝](docs/rollback.md)

## 驗證結果

原始版本在一台 arm64 Mac 驗證，當時使用 macOS 27.2.1、Chrome 158.0.8127.108、Codex 桌面版 26.1120.50957 及擴充功能 1.26.1130.10935。兩個角色各寫入 30 筆，再交替寫入 50 筆。兩端在同一網址各讀回 55 筆，本輪錯誤 Profile 寫入為 0。

本候選版通過 20 項自動測試。前一候選版另在沒有主機掛載的 Linux 測試機驗證，全新使用者安裝 Skill 後，斷網執行的 Codex CLI 0.172.0 在新聊天啟動前後都找到同一份使用者層級 Skill。這項測試涵蓋 Skill 發現。公開版在另一台 Mac 的真實登入寫入、完整重啟順序、長期運作及單側擴充功能斷線恢復，仍待驗證。[匿名逐筆紀錄](docs/form-run.csv) · [測試方法](docs/test-results.md)

Skill 依賴工具提供的觀察結果，作業系統層級的安全沙盒須另行建立。驗證通過後，使用者操作或瀏覽器狀態仍可能改變。升級 Chrome 或 Codex 後，請重新驗證。維護者接受附版本、實際落點及匿名負向案例的回報。[安全模型](SECURITY.md) · [架構圖](docs/architecture.md) · [維護方式](CONTRIBUTING.md)
