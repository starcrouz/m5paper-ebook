"""Replace the Chinese UI strings of the firmware with French ones.

Usage: python tools/translate_fr.py [--check]
  --check  only print the pixel width of each French string (30px UI font).
Run from the project root. Replacements are exact string literals ("...").
"""
import pathlib
import struct
import sys

# Glyph preload strings only warm the font cache: give them the Latin set.
LATIN = ("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
         "àâçéèêëîïôûùüœÀÂÇÉÈÊÎÔÛŒ«»'’:;!?-")

COMMON = {
    "取消": "Annuler",
    "未检测到TF卡，插入后点击屏幕重试": "Insérez une carte SD et touchez",
    "最近阅读": "Récents",
    "书名": "Titre",
    "阅读进度": "Progression",
    "最近导入": "Ajoutés",
    "内置": "Intégrée",
    "正在打开 ": "Ouverture ",
    "正在解析 ": "Analyse ",
    "加载中...": "Chargement...",
    "文件为空或读取失败": "Fichier vide ou illisible",
    "图片解析失败": "Image illisible",
    "系统已进入休眠": "En veille",
    "按下或拨动滚轮即可唤醒": "Molette pour réveiller",
    "向内长按滚轮键2秒即可唤醒": "Appui long 2 s sur la molette",
    "上次读完": "Fini (récent)",
    "已读完": "Fini",
    "未读": "Non lu",
    "上次阅读 · ": "Récent · ",
    "书架": "Livres",
    "未找到书籍。": "Aucun livre trouvé.",
    "< 上一页": "< Préc.",
    "下一页 >": "Suiv. >",
    "上一页": "Page préc.",
    "下一页": "Page suiv.",
    "传书": "Transfert",
    "设置": "Réglages",
    "休眠": "Veille",
    "未检测到TF卡": "Carte SD absente",
    "字体文件缺失，正在使用内置字体": "Police absente : police intégrée",
    "请通过“传书”上传字体文件": "Envoyez une police (Transfert)",
    "确定删除《": "Supprimer « ",
    "》？": " » ?",
    "删除书籍": "Supprimer le livre",
    "书籍文件和阅读记录都会删除，": "Le livre et sa progression",
    "此操作不可恢复。": "seront effacés pour de bon.",
    "删除": "Supprimer",
    "操作失败": "Échec de l'opération",
    "删除失败": "Échec de la suppression",
    "清除阅读记录": "Effacer la progression",
    "排序方式": "Trier par",
    "无法打开该书籍": "Impossible d'ouvrir ce livre",
    "恢复默认": "Défaut",
    "菜单": "Menu",
    "全刷": "Rafraîchir",
    "自动翻页": "Page auto",
    "无": "Aucune",
    "操作设置": "Commandes",
    "全刷间隔": "Rafraîchissement",
    " 页": " p.",
    "秒": " s",
    "点击区域": "Zones tactiles",
    "九宫格": "9 zones",
    "三栏": "3 zones",
    "滑动操作": "Glissements",
    "滚轮方向": "Sens molette",
    "反转": "Inversé",
    "正常": "Normal",
    "蓝牙翻页器": "Télécommande BT",
    "未连接": "Aucune",
    "返回": "Retour",
    "排版设置": "Mise en page",
    "自动翻页秒数": "Page auto (s)",
    "蓝牙翻页器暂未支持": "Bluetooth non pris en charge",
    "点区域切换功能": "Touchez une zone pour changer",
    "向左滑": "Vers la gauche",
    "向右滑": "Vers la droite",
    "向上滑": "Vers le haut",
    "向下滑": "Vers le bas",
    "无图片文件": "Aucune image",
    "当前选择": "Sélectionnée",
    "设为锁屏": "Fond de veille",
    "正文字体": "Police",
    "正文字号": "Taille",
    "固定": "Fixe",
    "阅读方向": "Orientation",
    "行间距": "Interligne",
    "页边距": "Marges",
    "段首缩进": "Alinéa",
    "行下虚线": "Réglure",
    "行间距 1.0-3.0": "Interligne 1.0-3.0",
    "自动翻页：开（": "Page auto : oui (",
    "秒）": " s)",
    "自动翻页：关": "Page auto : non",
    "目录": "Sommaire",
    "阅读设置": "Réglages",
    "按页码": "Page",
    "按百分比": "Pourcentage",
    "跳转 ": "Aller à ",
    "系统设置": "Réglages système",
    "界面字体": "Police menus",
    "休眠模式": "Mode veille",
    "浅休眠": "Légère",
    "深度休眠": "Profonde",
    "锁屏壁纸": "Fond d'écran",
    "选择": "Choisir",
    "未选择": "Aucun",
    "过期阅读记录": "Données obsolètes",
    "清理": "Vider",
    "字体缓存": "Cache polices",
    "使用说明": "Mode d'emploi",
    "阅读": "Lire",
    "清理中...": "Nettoyage...",
    "清理字体缓存": "Vider le cache",
    "没有未使用的缓存。": "Aucun cache inutilisé.",
    "正在使用的缓存会保留。": "Le cache actif est conservé.",
    "删除 ": "Supprimer ",
    " 个未使用的缓存，": " caches inutiles,",
    "共 ": "soit ",
    "。": ".",
    "确定": "OK",
    "暂无目录": "Pas de sommaire",
    "跳转": "Aller à",
    "WiFi 传书": "Transfert WiFi",
    "【 无线传书指南 】": "Transfert sans fil",
    "第一步：连接 WiFi 热点": "1. Connectez-vous au WiFi",
    "      SSID：M5PaperAP": "      SSID : M5PaperAP",
    "      密码：12345678": "      Mot de passe : 12345678",
    "第二步：打开浏览器访问": "2. Ouvrez dans un navigateur",
    "第三步：在网页中上传文件": "3. Envoyez vos fichiers",
    "结束传书": "Terminer",
    "开": "Oui",
    "关": "Non",
    "...取消": "...Annuler",
    "使用说明 · %d/%d": "Mode d'emploi · %d/%d",
    # glyph preloads
    "书架排序方式最近阅读书名阅读进度最近导入上次阅读上次读完已读完未读": LATIN,
    "上一页下一页传书设置休眠取消<>·/%0123456789.MBKBEPUBTXT ": "<>·/%0123456789.MBKBEPUBTXT ",
    "字体文件缺失，正在使用内置字体请通过“传书”上传字体文件": "Police absente : police intégrée (Transfert)",
    "目录阅读设置休眠": "Sommaire Réglages Veille",
    "目录暂无目录上一页下一页返回跳转…/0123456789.": LATIN + "…/0123456789.",
    "WiFi 传书结束SSID密码IP%0123456789.【】:：/": LATIN + "%0123456789./ ",
    "无线指南第一步连接热点密码第二步打开浏览器访问第三步在网页中上传文件": "",
    "返回使用说明0123456789/· ": LATIN + "0123456789/· ",
}

PER_FILE = {
    "src/ui/widgets/keypad.cpp": {"删除": "Effacer"},
    "src/ui/pages/system_settings_page.cpp": {"阅读设置": "Réglages de lecture"},
}

# Where each string ends up and the room it has (px), for --check.
LIMITS = {
    "Annuler": 180, "Transfert": 180, "Réglages": 180, "Veille": 180, "Livres": 180,
    "Retour": 270, "Commandes": 270, "Mise en page": 270, "Terminer": 540,
    "Défaut": 150, "Oui": 66, "Non": 66, "Effacer": 170, "OK": 170,
    "Fini (récent)": 200, "Non lu": 200, "3 zones": 230, "9 zones": 230,
    "Page": 200, "Pourcentage": 200,
}

SAMPLE_OLD_START = '"滚滚长江东逝水'
SAMPLE_NEW = ('"La pluie avait cessé vers le soir. Élise ouvrit la fenêtre et '
              'respira l\'odeur des pavés mouillés ; au loin, une horloge sonnait '
              'huit heures. Elle reprit son livre là où elle l\'avait laissé.\\n"\n'
              '      "« Encore un chapitre », se dit-elle, et la nuit passa sans '
              'qu\'elle y prît garde.";')

EXCLUDE = {"src/book/book_toc.cpp", "src/book/gbk_unicode_table.cpp",
           "src/book/gbk_unicode_data.cpp", "include/ui/pages/user_guide_text.h"}


def font_width(s, idx, size=30):
    return sum(idx[ord(c)] if ord(c) in idx else (size // 2 if c == ' ' else size)
               for c in s)


def load_advances(path):
    d = open(path, 'rb').read()
    count = struct.unpack_from('<I', d)[0]
    return {struct.unpack_from('<H', d, 134 + i * 16)[0]:
            struct.unpack_from('<H', d, 136 + i * 16)[0] for i in range(count)}


def main():
    root = pathlib.Path('.')
    if '--check' in sys.argv:
        idx = load_advances('assets/ui_font_30.bin')
        allv = set(COMMON.values()) | {v for m in PER_FILE.values() for v in m.values()}
        for v in sorted(allv, key=lambda v: -font_width(v, idx)):
            if v.startswith(LATIN[:5]):
                continue
            lim = LIMITS.get(v)
            flag = '  <-- TROP LONG' if lim and font_width(v, idx) > lim - 10 else ''
            print(f'{font_width(v, idx):4d}px {lim or "":>4} {v}{flag}')
        return
    total = 0
    files = list(root.glob('src/**/*.cpp')) + list(root.glob('include/**/*.h'))
    for p in files:
        rel = p.as_posix()
        if rel in EXCLUDE:
            continue
        text = p.read_text(encoding='utf-8')
        orig = text
        if SAMPLE_OLD_START in text:
            start = text.index(SAMPLE_OLD_START)
            end = text.index('";', start) + 2
            text = text[:start] + SAMPLE_NEW + text[end:]
        mapping = dict(COMMON)
        mapping.update(PER_FILE.get(rel, {}))
        # Longest first so "删除 " is not eaten by "删除".
        for old in sorted(mapping, key=len, reverse=True):
            new = mapping[old].replace('\\', '\\\\').replace('"', '\\"')
            n = text.count(f'"{old}"')
            if n:
                text = text.replace(f'"{old}"', f'"{new}"')
                total += n
        if text != orig:
            p.write_text(text, encoding='utf-8')
    print(f'{total} littéraux remplacés')


if __name__ == '__main__':
    main()
