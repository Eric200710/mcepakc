# -*- coding: utf-8 -*-
"""
AI Agent 90 秒快報演示 PDF 產生腳本
核心主軸：
1. AI Agent Skill 自主開發與架構封裝
2. 多網站 API 跨平台連動 (Minecraft-Heads REST API + Mineskin V2 Queue API + Mojang 官方 CDN)
3. 減壓腳本與程序化生成 (UV 拓撲校準、生物學多態參數、SNBT 自動化管線)
4. 遊戲內實際運作成果 (包含滿版大箱實機道具截圖與 UV 校準圖)

版型：16:9 (960x540pt)，Swiss Style (IKB 克萊因藍)，微軟正黑體，0 破圖。
"""

import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from PIL import Image

W, H = 960, 540

# 配色系統
INK     = colors.HexColor('#0a0a0a')
PAPER   = colors.HexColor('#fafaf8')
GREY1   = colors.HexColor('#f2f2f0')
GREY2   = colors.HexColor('#d8d8d4')
GREY3   = colors.HexColor('#6b6b6b')
ACCENT  = colors.HexColor('#002FA7')   # International Klein Blue (IKB)
CARD_BG = colors.HexColor('#ffffff')
CODE_BG = colors.HexColor('#16181d')
WHITE   = colors.white
DARK_BG = colors.HexColor('#0d0f12')

FONT_DIR = r'C:\Windows\Fonts'
pdfmetrics.registerFont(TTFont('MSJH', os.path.join(FONT_DIR, 'msjh.ttc'), subfontIndex=0))
pdfmetrics.registerFont(TTFont('MSJH-Bold', os.path.join(FONT_DIR, 'msjhbd.ttc'), subfontIndex=0))

ZH = 'MSJH'
ZH_B = 'MSJH-Bold'

IMAGES_DIR = r'd:\ag\mcepack\ppt\images'

def draw_header(c, page_num, total_pages, title_kicker, page_title):
    # 背景底色
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    
    # 頂部裝飾條
    c.setFillColor(ACCENT)
    c.rect(0, H - 4, W, 4, fill=1, stroke=0)
    
    # Kicker
    c.setFont(ZH_B, 10)
    c.setFillColor(ACCENT)
    c.drawString(48, H - 32, title_kicker.upper())
    
    # 標題
    c.setFont(ZH_B, 20)
    c.setFillColor(INK)
    c.drawString(48, H - 56, page_title)
    
    # 頁碼
    c.setFont(ZH, 10)
    c.setFillColor(GREY3)
    c.drawRightString(W - 48, H - 40, f"{page_num:02d} / {total_pages:02d}")
    
    # 分隔線
    c.setStrokeColor(GREY2)
    c.setLineWidth(0.75)
    c.line(48, H - 68, W - 48, H - 68)

def draw_card(c, x, y, w, h, bg=CARD_BG, border=GREY2, radius=6):
    c.setFillColor(bg)
    c.setStrokeColor(border)
    c.setLineWidth(0.75)
    c.roundRect(x, y, w, h, radius, fill=1, stroke=1)

# ========================================================
# Slide 1: 封面 (90 秒簡報開場)
# ========================================================
def slide_1_cover(c):
    c.setFillColor(DARK_BG)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    
    # 裝飾線條
    c.setFillColor(ACCENT)
    c.rect(48, H - 120, 6, 96, fill=1, stroke=0)
    
    # 主標題
    c.setFont(ZH_B, 34)
    c.setFillColor(WHITE)
    c.drawString(68, H - 65, "AI Agent Skill 全自動化生態管線")
    c.drawString(68, H - 105, "多 API 整合、程序化減壓與實機部署")
    
    # 副標題
    c.setFont(ZH, 13)
    c.setFillColor(GREY3)
    c.drawString(68, H - 145, "Minecraft 頭顱生態包全自主閉環研發歷程 ── 90 秒技術成果匯報")
    
    # 核心亮點卡片 (3 大模組)
    cards = [
        ("AI Agent Skill 自主架構", "以標準 SKILL.md 定義行為契約，自製 4 大專用外掛技能，模型自主推演無人工代碼干預。"),
        ("多網站 API 跨域聯動", "打通 Minecraft-Heads 3700+ 材質庫、Mineskin 隊列服務與 Mojang 官方皮膚 CDN。"),
        ("程序化生成與減壓腳本", "解耦 Minecraft 6 面 UV 拓撲，三色直角坐標校準，自動計算配方與 86 頁直系成就百科。")
    ]
    
    card_w = (W - 96 - 32) / 3
    for i, (ctitle, cdesc) in enumerate(cards):
        cx = 48 + i * (card_w + 16)
        cy = 80
        draw_card(c, cx, cy, card_w, 200, bg=colors.HexColor('#16181d'), border=colors.HexColor('#2a2d34'), radius=8)
        
        # 標號
        c.setFont(ZH_B, 22)
        c.setFillColor(ACCENT)
        c.drawString(cx + 20, cy + 155, f"0{i+1}")
        
        # 卡片標題
        c.setFont(ZH_B, 14)
        c.setFillColor(WHITE)
        c.drawString(cx + 20, cy + 125, ctitle)
        
        # 說明文字換行
        c.setFont(ZH, 10.5)
        c.setFillColor(colors.HexColor('#a0a0a0'))
        words = cdesc
        # 簡易兩行輸出
        c.drawString(cx + 20, cy + 85, cdesc[:22])
        c.drawString(cx + 20, cy + 65, cdesc[22:45])
        c.drawString(cx + 20, cy + 45, cdesc[45:])

    # 底部資訊
    c.setFont(ZH, 10)
    c.setFillColor(GREY3)
    c.drawString(48, 36, "專案代碼：ebrewing Datapack  |  技術棧：Python, ReportLab, REST API, NBT SNBT, Mojang Protocol")
    c.showPage()

# ========================================================
# Slide 2: AI Agent Skill 架構與自主推演 (大腦與手腳)
# ========================================================
def slide_2_skills(c):
    draw_header(c, 2, 6, "ARCHITECTURE & AUTONOMY", "AI Agent Skill：從對話指令到自封裝技能庫")
    
    # 左側：Skill 定義與機制剖析
    draw_card(c, 48, 80, 420, 370)
    c.setFont(ZH_B, 15)
    c.setFillColor(ACCENT)
    c.drawString(68, 415, "什麼是 AI Agent Skill？")
    
    c.setFont(ZH, 11)
    c.setFillColor(INK)
    text_lines = [
        "傳統 AI 僅能輸出文字片段，而 AI Agent Skill 則是赋予 AI",
        "可持久化呼叫的『專用工具箱』與『領域專業指令契約』。",
        "",
        "本專案自主封裝了 4 大核心 Agent Skills：",
        "• ebrewing-drink-builder：飲料配方生成與 SNBT NBT 封裝",
        "• ebrewing-fish-builder：魚類權重計算與生物群系 Loot Table 注入",
        "• ebrewing-special-builder：進階特調酒與成就進度聯動",
        "• minecraft-skin-generator：水生生物程序化外觀與自動換膚",
        "",
        "自主工作流：",
        "用戶提出需求 ➔ Agent 自主拆解任務 ➔ 呼叫內部專屬腳本",
        "➔ 自動比對去重 ➔ 驗證語法與防破圖 ➔ 本地 Git Commit 備份。"
    ]
    curr_y = 385
    for tl in text_lines:
        if tl.startswith("•"):
            c.setFont(ZH_B, 10.5)
            c.setFillColor(colors.HexColor('#1a1a1a'))
        else:
            c.setFont(ZH, 10.5)
            c.setFillColor(GREY3 if not tl.startswith("本專案") else INK)
        c.drawString(68, curr_y, tl)
        curr_y -= 21

    # 右側：Skill YAML 結構與自動化管線示意
    draw_card(c, 492, 80, 420, 370, bg=CODE_BG, border=CODE_BG)
    c.setFont(ZH_B, 13)
    c.setFillColor(colors.HexColor('#00d2ff'))
    c.drawString(512, 418, "SKILL.md 宣告式規格與執行環境")
    
    code_snippets = [
        "---",
        "name: ebrewing-drink-builder",
        "description: 自動化飲料與水生生物配方管線",
        "tools:",
        "  - scripts/head_lookup.py           # API 探測",
        "  - scripts/ingredient_engine.py     # 效果字典計算",
        "  - scripts/mineskin_uploader.py     # 官方 CDN 簽署",
        "---",
        "",
        "# Agent 執行決策鏈：",
        "1. 查詢快取與遠端 API (檢索未重複貼圖)",
        "2. 依食材字典遞迴解析藥水效果 (Duration & Amp)",
        "3. 注入 -100% 互動距離屬性修飾符 (防放置)",
        "4. 建立直系單鏈成就百科 JSON (樹狀分類)",
        "5. 執行 VS16 (\\ufe0f) 掃描器，剔除方塊破圖"
    ]
    cy = 390
    for cs in code_snippets:
        if cs.startswith("#"):
            c.setFont(ZH_B, 10)
            c.setFillColor(colors.HexColor('#85e89d'))
        elif ":" in cs and not cs.startswith(" "):
            c.setFont(ZH_B, 9.5)
            c.setFillColor(colors.HexColor('#79b8ff'))
        else:
            c.setFont(ZH, 9)
            c.setFillColor(colors.HexColor('#b3b9c5'))
        c.drawString(512, cy, cs)
        cy -= 20
        
    c.showPage()

# ========================================================
# Slide 3: 多網站 API 跨域串聯
# ========================================================
def slide_3_apis(c):
    draw_header(c, 3, 6, "API ECOSYSTEM & PIPELINE", "多網站 API 跨域連動：無帳號隱私風險之官方閉環")
    
    # 三大 API 橫向卡片
    col_w = (W - 96 - 32) / 3
    apis = [
        ("01. Minecraft-Heads API", "海量資源檢索庫", "#0055ff", [
            "• 端點：scripts/api.php?tags=true",
            "• 資料量：檢索 3700+ 款自訂材質",
            "• 智慧篩選：白名單過濾實體飲料與水生物種，黑名單剔除方塊、裝飾物與冗餘物件",
            "• 本地雜湊去重：與既有 117 款條目即時雜湊比對，達成 100% 完全不重複！"
        ]),
        ("02. Mineskin V2 API", "無感免登入換膚服務", "#e056fd", [
            "• 端點：/v2/generate 與 /v2/queue",
            "• 突破限制：使用者無需交出微軟密碼或遊戲憑證，徹底保障個資安全",
            "• 隊列輪詢：支援非同步排隊任務，Agent 背景輪詢並自動處理 Rate Limit",
            "• 簽署產權：取得 Mojang 伺服器認證簽署之 Texture Value 與 Signature"
        ]),
        ("03. Mojang 官方 CDN", "永久官方皮膚伺服器", "#00b894", [
            "• 網域：textures.minecraft.net",
            "• 永久有效：材質由微軟伺服器託管，客戶端無需安裝任何材質包模組",
            "• 原版相容：完美適配 1.20.5+ / 1.21 profile 組件結構",
            "• 高速快取：全球 CDN 加速，伺服器多人連線零延遲同步外觀"
        ])
    ]
    
    for i, (atitle, asub, acol, aitems) in enumerate(apis):
        ax = 48 + i * (col_w + 16)
        ay = 90
        draw_card(c, ax, ay, col_w, 360)
        
        # 標題底條
        c.setFillColor(colors.HexColor(acol))
        c.rect(ax, ay + 315, col_w, 45, fill=1, stroke=0)
        
        c.setFont(ZH_B, 13)
        c.setFillColor(WHITE)
        c.drawString(ax + 16, ay + 338, atitle)
        c.setFont(ZH, 9.5)
        c.drawString(ax + 16, ay + 323, asub)
        
        # 內容
        iy = ay + 285
        for item in aitems:
            c.setFont(ZH, 9.5)
            c.setFillColor(INK)
            # 自動折行
            if len(item) > 22:
                c.drawString(ax + 14, iy, item[:22])
                c.drawString(ax + 24, iy - 16, item[22:])
                iy -= 36
            else:
                c.drawString(ax + 14, iy, item)
                iy -= 26

    c.showPage()

# ========================================================
# Slide 4: 減壓腳本與程序化生成 (UV校準實測)
# ========================================================
def slide_4_uv_calibration(c):
    draw_header(c, 4, 6, "UV TOPOLOGY & PROCEDURAL ENGINE", "程序化減壓腳本：三色空間坐標與接面校準")
    
    # 左側：校準原理解析
    draw_card(c, 48, 80, 430, 370)
    c.setFont(ZH_B, 15)
    c.setFillColor(ACCENT)
    c.drawString(68, 415, "解耦 6 面 UV 拓撲與接面修復")
    
    c.setFont(ZH, 10.5)
    c.setFillColor(INK)
    uv_points = [
        "1. 坐標空間重新定義：",
        "   • 正面 (Front 🔴)：(8, 8) ~ (15, 15)，前右下直角落在 (8, 15)",
        "   • 右面 (Right 🔵)：(0, 8) ~ (7, 15)，與正面形成前右下三色直角",
        "   • 底面 (Bottom 🟡)：(16, 0) ~ (23, 7)，與正面底緣完美無縫接合",
        "   • 背面 (Back ⚫)：(24, 8) ~ (31, 15)，後左上角落在 (31, 8)",
        "",
        "2. 消除 4 個黑點之眼睛演算法重構：",
        "   • 原程式誤在正面與側面重複繪製眼點，導致 3D 視角出現 4 個黑點。",
        "   • 經校準後回歸自然魚類構造：固定於左右兩側臉部 (38, 10) 與 (49, 10)，",
        "     每側各 1 顆靈動黑眼球 + 白色高光，正面保持簡潔流線吻部！",
        "",
        "3. 食材與生態系減壓辭典 (ingredient_engine.py)：",
        "   • 輸入小麥、甜莓等食材，自動遞迴計算藥水 Buff 增益時長。",
        "   • 綁定 9 大生態域特殊屬性，減輕手動配置巨量 NBT 的心智負擔。"
    ]
    uy = 385
    for up in uv_points:
        if up.startswith("1.") or up.startswith("2.") or up.startswith("3."):
            c.setFont(ZH_B, 11)
            c.setFillColor(ACCENT)
        else:
            c.setFont(ZH, 9.5)
            c.setFillColor(INK)
        c.drawString(68, uy, up)
        uy -= 18

    # 右側：嵌入使用者上傳的校準圖片
    draw_card(c, 498, 80, 414, 370)
    c.setFont(ZH_B, 13)
    c.setFillColor(INK)
    c.drawString(518, 418, "三色直角與接面對齊標記 (實機校準圖)")
    
    cal_img_1 = os.path.join(IMAGES_DIR, "calibration_uv_full.png")
    cal_img_2 = os.path.join(IMAGES_DIR, "calibration_uv_points.png")
    
    if os.path.exists(cal_img_1):
        # 放大繪製校準圖 1
        c.drawImage(cal_img_1, 518, 240, width=170, height=170, preserveAspectRatio=True)
    if os.path.exists(cal_img_2):
        # 放大繪製校準圖 2
        c.drawImage(cal_img_2, 715, 240, width=170, height=170, preserveAspectRatio=True)
        
    c.setFont(ZH, 9)
    c.setFillColor(GREY3)
    c.drawString(518, 220, "▲ 左：全展開 64x64 面向延伸標記    右：前右下三色角點與後左上點標記")
    
    # 底部加上成果小卡
    draw_card(c, 518, 95, 374, 110, bg=GREY1, border=GREY2)
    c.setFont(ZH_B, 11)
    c.setFillColor(ACCENT)
    c.drawString(532, 180, "✅ 校準後自動達成之工程指標：")
    c.setFont(ZH, 9.5)
    c.setFillColor(INK)
    c.drawString(532, 158, "• 3D 頭顱方塊旋轉時接面 100% 閉合，零撕裂拉伸")
    c.drawString(532, 138, "• 5 款皮膚重新生成並全面換裝至資料包")
    c.drawString(532, 118, "• 徹底清除隱形 VS16 (\\ufe0f) 字符，Minecraft 原生字型 0 破圖")

    c.showPage()

# ========================================================
# Slide 5: 實機成果展示 (雙圖鑑實測)
# ========================================================
def slide_5_in_game_showcase(c):
    draw_header(c, 5, 6, "PRODUCTION SHOWCASE", "遊戲實機運作：166 款自訂珍品與二元大百科")
    
    # 上方圖片：滿箱飲料與魚類展示
    draw_card(c, 48, 270, 864, 180)
    c.setFont(ZH_B, 12)
    c.setFillColor(ACCENT)
    c.drawString(64, 432, "📦 遊戲內實裝大箱物品欄 (166 款全自動獲取展示)")
    
    inv_all = os.path.join(IMAGES_DIR, "game_inventory_all.png")
    if os.path.exists(inv_all):
        # 繪製全物品大箱截圖
        c.drawImage(inv_all, 64, 285, width=420, height=135, preserveAspectRatio=True)
        
    # 上右文字
    c.setFont(ZH_B, 11)
    c.setFillColor(INK)
    c.drawString(510, 400, "【/function ebrewing:get_all】一鍵全開箱")
    c.setFont(ZH, 9.5)
    c.setFillColor(GREY3)
    c.drawString(510, 375, "• 飲品庫存：23 款 Sugar 基礎水、12 款金牌名酒、")
    c.drawString(510, 355, "  5 款秘傳藥劑、14 款大師特調、25 款全新擴充手搖飲料。")
    c.drawString(510, 335, "• 全數套用 -100% 方塊互動距離，防止誤放為頭顱方塊。")
    c.drawString(510, 315, "• 隱藏 attribute_modifiers 標籤，資訊介面極致純淨清爽。")

    # 下方圖片：生態魚類圖鑑
    draw_card(c, 48, 75, 864, 180)
    c.setFont(ZH_B, 12)
    c.setFillColor(ACCENT)
    c.drawString(64, 237, "🐟 九大生態域水生生物特寫 (深海圖鑑、小丑魚、虎皮魚與寄居蟹)")
    
    inv_fish = os.path.join(IMAGES_DIR, "game_inventory_fish.png")
    if os.path.exists(inv_fish):
        c.drawImage(inv_fish, 64, 90, width=420, height=135, preserveAspectRatio=True)
        
    # 下右文字
    c.setFont(ZH_B, 11)
    c.setFillColor(INK)
    c.drawString(510, 205, "【成就百科系統】：直系單鏈結構 0 雜亂")
    c.setFont(ZH, 9.5)
    c.setFillColor(GREY3)
    c.drawString(510, 180, "• 根成就 (root) 俐落二分為【飲品工坊】與【深海圖鑑】。")
    c.drawString(510, 160, "• 魚類依照釣出條件分流：特殊魚餌專用池優先歸屬，")
    c.drawString(510, 140, "  其餘依 9 大生態群系直系排列，總覽 86 條常規生態魚。")
    c.drawString(510, 120, "• 62 條傳說魚王全數從圖鑑移出，完美封存釣獲彩蛋之驚喜感！")

    c.showPage()

# ========================================================
# Slide 6: 結語與技術複盤
# ========================================================
def slide_6_summary(c):
    c.setFillColor(DARK_BG)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    
    # 頂部小標
    c.setFont(ZH_B, 12)
    c.setFillColor(ACCENT)
    c.drawString(48, H - 50, "SUMMARY & FUTURE SCOPE")
    
    c.setFont(ZH_B, 26)
    c.setFillColor(WHITE)
    c.drawString(48, H - 85, "技術複盤：AI Agent 在現代遊戲模組開發的典範轉移")
    
    # 4 塊總結卡片
    metrics = [
        ("效率飛躍", "手動建構 166 款物品與 148 頁百科需花費數天；AI Agent Skill 配合 API 管線於數分鐘內全自動化完成。"),
        ("多系統無縫整合", "REST API 檢索 ➔ 非同步 Queue 上傳 ➔ 官方 CDN 簽署 ➔ SNBT / Loot Table 注入 ➔ Git 本地版本控管。"),
        ("細節極致苛求", "三色坐標校準避免貼圖扭曲、雙側面單眼消除 4 黑點、剔除 VS16 (\\ufe0f) 保證原生字型零方塊破圖。"),
        ("高度模組化擴展", "技能檔案已完全封裝至 minecraft-agent-skills/，未來任何新增生態域或新調酒只需一行對話即可秒級部署！")
    ]
    
    card_w = (W - 96 - 24) / 2
    for i, (mtitle, mdesc) in enumerate(metrics):
        col_idx = i % 2
        row_idx = i // 2
        mx = 48 + col_idx * (card_w + 24)
        my = H - 240 - row_idx * 135
        
        draw_card(c, mx, my, card_w, 115, bg=colors.HexColor('#16181d'), border=colors.HexColor('#272b34'), radius=6)
        
        c.setFont(ZH_B, 14)
        c.setFillColor(ACCENT)
        c.drawString(mx + 20, my + 82, f"✔  {mtitle}")
        
        c.setFont(ZH, 10)
        c.setFillColor(colors.HexColor('#cccccc'))
        if len(mdesc) > 30:
            c.drawString(mx + 20, my + 52, mdesc[:30])
            c.drawString(mx + 20, my + 32, mdesc[30:])
        else:
            c.drawString(mx + 20, my + 45, mdesc)
            
    # 底部感謝與 Repo 連結
    c.setStrokeColor(colors.HexColor('#2a2d34'))
    c.setLineWidth(1)
    c.line(48, 70, W - 48, 70)
    
    c.setFont(ZH_B, 12)
    c.setFillColor(WHITE)
    c.drawString(48, 42, "GitHub 開源儲存庫：https://github.com/Eric200710/mcepakc")
    c.setFont(ZH, 11)
    c.setFillColor(GREY3)
    c.drawRightString(W - 48, 42, "匯報完畢 ── 感謝聆聽！")
    
    c.showPage()

# ========================================================
# 執行生成
# ========================================================
def generate_pdf(output_path):
    c = rl_canvas.Canvas(output_path, pagesize=(W, H))
    c.setTitle("AI Agent Skill 90秒技術成果匯報")
    c.setAuthor("Antigravity AI Agent")
    
    print("正在繪製 Slide 1: 封面...")
    slide_1_cover(c)
    
    print("正在繪製 Slide 2: AI Agent Skill 架構...")
    slide_2_skills(c)
    
    print("正在繪製 Slide 3: 多網站 API 跨域連動...")
    slide_3_apis(c)
    
    print("正在繪製 Slide 4: 程序化減壓與 UV 校準...")
    slide_4_uv_calibration(c)
    
    print("正在繪製 Slide 5: 遊戲實機運作展示...")
    slide_5_in_game_showcase(c)
    
    print("正在繪製 Slide 6: 結語與技術複盤...")
    slide_6_summary(c)
    
    c.save()
    print(f"\n🎉 成功生成 90 秒技術成果展示 PDF: {output_path}")

if __name__ == "__main__":
    out_pdf = r"d:\ag\mcepack\ppt\ai_agent_90s_presentation.pdf"
    generate_pdf(out_pdf)
