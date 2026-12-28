"""Item names, labels, help lines, monsters and quest goals, built from glossary.md's name tables.
    python -X utf8 tools/names.py     work/tl/fix_names.tsv for `batches.py fix`; exits 1 on a name without English"""
import json
import re
import sys
import textwrap
import unicodedata
from pathlib import Path

import batches

OUT = Path("work/tl/fix_names.tsv")
KINDS = {"剣": "Sword", "斧": "Axe", "槍": "Spear"}
ELEMENTS = {"氷": "ice", "雷": "thunder", "毒": "poison", "炎": "fire", "鉄": "iron"}
FAMILIES = {"女神": "Goddess", "べろんちょ": "Beroncho", "カエル": "Frog", "ロード": "Lord", "ナイト": "Knight", "マミー": "Mummy",
            "ゴーレム": "Golem", "ドラゴン": "Dragon"}
SHIELDS = {
    "特殊効能なし": "No special effect", "フロア内に落ちている宝箱の数が分かる": "Counts the chests on the floor",
    "盾が盗まれない": "Cannot be stolen", "トラップが見える": "Reveals traps", "毒の効果を防ぐ": "Blocks poison",
    "モンスターのレベルが分かる": "Shows monster levels", "目潰し効果を防ぐ": "Blocks blinding",
    "運の能力が上昇する": "Raises luck", "マップが全て見える": "Reveals the whole map",
    "耐久度が減らない": "Its durability never drops",
}
HELP = {
    "食べるとＨＰをちょっぴり回復させる": "Eat it to restore a tiny bit of HP.",
    "食べるとＨＰを少し回復させる": "Eat it to restore a little HP.",
    "食べるとＨＰをかなり回復させる": "Eat it to restore a lot of HP.",
    "食べるとＨＰを完全回復させる": "Eat it to restore all HP.",
    "食べるとＨＰが回復するか、ＨＰが１になる": "Eat it to either restore HP or drop to 1 HP.",
    "食べるとＨＰが全回復するか、ＨＰが１になる": "Eat it to either restore all HP or drop to 1 HP.",
    "食べると、毒を取り除く": "Eat it to cure poison.",
    "食べると、毒を取り除き、そのフロアでは毒を受けない": "Eat it to cure poison and be immune to it on this floor.",
    "食べるとＨＰが１／５の状態の時、攻撃力が１０倍になる": "Eat it to get 10 times the attack while HP is at 1/5.",
    "食べると、そのフロアではダメージを受けない": "Eat it to take no damage on this floor.",
    "食べると、そのフロアでは攻撃力２倍": "Eat it to double attack on this floor.",
    "食べると、そのフロアでは防御力１．５倍": "Eat it to get 1.5 times the defense on this floor.",
    "使うとニオイが１０減少する": "Use it to lower Smell by 10.",
    "使うとニオイが２０減少する": "Use it to lower Smell by 20.",
    "使うとニオイが５０減少する": "Use it to lower Smell by 50.",
    "使うとニオイが８０減少する": "Use it to lower Smell by 80.",
    "使うとニオイが１００減少するか１００増える": "Use it to either lower or raise Smell by 100.",
    "使うと、ニオイが０になる": "Use it to bring Smell down to 0.",
    "使うと、そのフロアではニオイが増加しない": "Use it to stop Smell from rising on this floor.",
    "そのフロアに配置されている罠が見える": "Reveals the traps placed on this floor.",
    "モンスターの左上にレベルが表示される": "Shows each monster's level at its upper left.",
    "そのフロアに落ちている宝の数が分かる": "Tells you how many treasures lie on this floor.",
    "使うと、ダンジョン内のセーブ回数が増える": "Use it to gain more saves inside the dungeon.",
    "使うと、ダンジョンから脱出する": "Use it to escape from the dungeon.",
    "使うことでフロアを１つ進める": "Use it to advance 1 floor.",
    "使うことでフロアを５つ進めるか、戻る": "Use it to either advance or go back 5 floors.",
    "使うことで、レベルを１つ上げる": "Use it to go up 1 level.",
    "使うことで、レベルを２つ上げるか下げる": "Use it to go either up or down 2 levels.",
    "装備している武器の耐久度が１０上がる": "Raises the durability of the equipped weapon by 10.",
    "装備している盾の耐久度が１０上がる": "Raises the durability of the equipped shield by 10.",
    "装備している武器の耐久度が３０上がる": "Raises the durability of the equipped weapon by 30.",
    "装備している盾の耐久度が３０上がる": "Raises the durability of the equipped shield by 30.",
    "装備している武器の耐久度が３０上がるか、３０下がる": "Either raises or lowers the equipped weapon's durability by 30.",
    "装備している盾の耐久度が３０上がるか、３０下がる": "Either raises or lowers the equipped shield's durability by 30.",
    "ダン吉に炎魔法をフル補充する": "Fully restocks Dankichi's fire magic.",
    "ダン吉に氷魔法をフル補充する": "Fully restocks Dankichi's ice magic.",
    "ダン吉に雷魔法をフル補充する": "Fully restocks Dankichi's thunder magic.",
    "ダン吉に毒魔法をフル補充する": "Fully restocks Dankichi's poison magic.",
    "ダン吉に鉄魔法をフル補充する": "Fully restocks Dankichi's iron magic.",
    "使うことでフロアの罠が見える": "Use it to reveal the traps on the floor.",
    "そのフロアのマップが見える": "Reveals the map of this floor.",
    "そのフロアのモンスターを消し去る": "Wipes out the monsters on this floor.",
    "そのフロアのトラップを全て消し去る": "Wipes out all the traps on this floor.",
    "そのフロアのトラップにかかりづらくなる": "Helps you avoid the traps on this floor.",
    "吐き出すと小ダメージを与えられる": "Spit it out to deal light damage.",
    "吐き出すと中ダメージを与えられる": "Spit it out to deal medium damage.",
    "吐き出すと大ダメージを与えられる": "Spit it out to deal heavy damage.",
    "吐き出すと一撃で倒せるときがある": "Spit it out for a chance to kill in one hit.",
    "吐き出すと一定時間モンスターを停止させることができる": "Spit it out to stop a monster in its tracks for a while.",
    "吐き出すと敵にダメージを与える": "Spit it out to damage an enemy.",
    "同じフロアの別の場所に出る": "Takes you somewhere else on the same floor.",
    "そのフロアの脱出扉がマップに表示される": "Shows this floor's exit door on the map.",
    "高価なお宝（売るとけっこうな値段になる）": "A valuable treasure. (It sells for quite a price.)",
    "ダイヤのニセモノ": "A fake diamond.",
    "宝箱の出現を禁止するマテリアル": "A Material that stops chests from appearing.",
    "回復を禁止するマテリアル": "A Material that forbids healing.",
    "ダン吉を禁止するマテリアル": "A Material that forbids Dankichi.",
    "モンスターが強くなるマテリアル": "A Material that makes monsters stronger.",
    "会心の一撃が出やすくなるマテリアル": "A Material that makes critical hits more likely.",
    "己のダンジョンを作る上で必要なプレート": "A Plate you need to build My Dungeon.",
    "毒状態になり、一定時間ダメージを受け続ける": "Poisons you, dealing damage for a while.",
    "ヤリが地面から飛び出し、ダメージを受ける": "Spears shoot out of the ground and hurt you.",
    "地面に穴が開き、強制的に次の階層へ移動させられる": "The ground opens up and drops you to the next floor.",
    "プレイヤーの居場所を知らせる警報が鳴る": "Sounds an alarm that gives away where you are.",
    "踏むと近くの罠を作動させる": "Step on it to set off a nearby trap.",
    "ＨＰが完全回復する": "Restores all HP.",
    "同じフロアの別の場所に移動する": "Moves you somewhere else on the same floor.",
    "火がつく": "It lights up.",
    "ドア": "A door.",
    "ドアが爆発して、ダメージを受ける": "The door explodes and hurts you.",
    "壁のように見えるが通りに抜けできる": "Looks like a wall, but you can walk through it.",
    "通路として通ることができる": "Break it and it becomes a passage.",
    "ドアを開けるとダメージを受ける": "Opening the door hurts you.",
    "邪魔で通り抜けできない": "It is in the way, so you cannot get past.",
    "当たるとダメージを受ける": "Hurts you if it hits you.",
    "メッセージを表示する": "Shows a message.",
    "魔法をひとつ吸い込む": "You inhale one spell.",
    "毒にかかる": "Poisons you.",
    "使用不可": "Cannot be used.",
}
missing = []


def tables():
    """{section heading: {JP: English}} of glossary.md's name tables."""
    out, heading = {}, ""
    for line in Path("glossary.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            heading = line[3:].split()[0]
        elif line.startswith("| ") and not line.startswith("| JP"):
            jp, en = (c.strip() for c in line.split("|")[1:3])
            out.setdefault(heading, {})[jp] = en.split(" / ")[0]
    return out


T = tables()
NAMES = {**T["Monster"], **T["Trap"], **T["Item"]}
MATERIALS = {**T["Material"], **T["Monster"], **T["Trap"]}


def look(table, jp):
    if jp not in table:
        missing.append(jp)
    return table.get(jp, "?")


def name(jp):
    if jp.endswith("ＭＰ"):
        return look(T["Plate"], jp[:-2].strip()) + " MP"
    if m := re.fullmatch("影響Ｌｖ(.+)Ｍ", jp):
        return f"Influence Level {unicodedata.normalize('NFKC', m[1])} M"
    if jp.endswith("Ｍ"):
        return look(MATERIALS, jp[:-1]) + " M"
    return look(NAMES, jp)


def label(jp):
    rows = textwrap.wrap(name(jp), 14, break_on_hyphens=False)
    if len(rows) > 2:
        missing.append(f"{jp}: {rows} needs three label rows")
    return "{lf}".join(rows)


def help_line(jp):
    jp = jp.replace("{lf}", "")
    plain = unicodedata.normalize("NFKC", jp)
    if m := re.fullmatch(r"《武器》:攻撃力(\d+)の(.)。(.+?)。\(L[vV]\.(\d)\)", plain):
        family = re.fullmatch(r"(.+)族に(?:対して)?強い", m[3])
        effect = (f"Strong against {FAMILIES.get(family[1]) or look(T['Monster'], family[1])} types" if family
                  else look(SHIELDS, m[3]))
        return f"[Weapon] Level {m[4]} {KINDS[m[2]].lower()}, attack {m[1]}. {effect}."
    if m := re.fullmatch(r"《盾》:防御力(\d+)の盾。(.+?)。\(Lv\.(\d)\)", plain):
        element = re.fullmatch("属性・(.)の通常攻撃ダメージを低下", m[2])
        effect = f"Weakens normal {ELEMENTS[element[1]]}-element attacks" if element else look(SHIELDS, m[2])
        return f"[Shield] Level {m[3]}, defense {m[1]}. {effect}."
    if m := re.fullmatch("(トラップ|モンスター|属性)『(.+)』のマテリアル", jp):
        kind = {"トラップ": "trap", "モンスター": "monster", "属性": "element"}[m[1]]
        return f"A Material for the {kind} '{look(MATERIALS, m[2])}'."
    if m := re.fullmatch("影響Ｌｖ(.+)のマテリアル", jp):
        return f"An Influence Level {unicodedata.normalize('NFKC', m[1])} Material."
    if m := re.fullmatch("(.+)のような形をしたプレート", jp):
        return f"A Plate shaped like {'the ' if m[1][-1] == '星' else ''}{look(T['Plate'], m[1])}."
    return look(HELP, jp)


def goal(jp):
    """※《X》を手に入れろ and ※《Xをn匹》倒せ. The counting goals are translated by hand."""
    if m := re.fullmatch(r"※《(.+)》を手に入れろ(\{e\})?", jp):
        return f"* Obtain [{look(NAMES, m[1])}]{m[2] or ''}"
    if m := re.fullmatch(r"※《(.+?)(?:を(.)匹)?》を?倒せ\{e\}", jp):
        if m[1] in T["Monster"]:
            count = " x" + unicodedata.normalize("NFKC", m[2]) if m[2] else ""
            return f"* Defeat [{T['Monster'][m[1]]}{count}]{{e}}"
    return None


def main():
    makers = {"item_name": name, "item_label": lambda jp: label(NAME_OF.pop(0)), "item_help": help_line, "monster":
              lambda jp: "-" if jp == "ー" else look(T["Monster"], jp), "quest_goal": goal}
    rows = []
    for group, make in makers.items():
        entries = [e for e in json.loads(Path(f"script/{group}.json").read_text(encoding="utf-8"))
                   if e["status"] in ("todo", "done")]
        if group == "item_name":
            NAME_OF = [e["jp"].replace("{lf}", "") for e in entries]
        rows += [(e["id"], en) for e in entries if (en := make(e["jp"]))]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(f"{i}\t{en}\n" for i, en in rows), encoding="utf-8", newline="\n")
    print(f"{len(rows)} rows to {OUT}")
    sys.exit("no English for: " + ", ".join(sorted(set(missing))) if missing else 0)


if __name__ == "__main__":
    main()
