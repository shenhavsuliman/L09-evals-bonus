# תרגיל הבונוס – מניסוי כיתה לניסוי אמיתי (Evals)

תרגיל הבונוס של שיעור 9 בקורס "בינה מלאכותית יוצרת / AI Agents & Vibe Coding" (ד"ר יורם סגל).
מגישה: שנהב סולימן. עבודה אישית, כנדרש בבונוס; אין שותף, ולכן שני סבבי התיוג הם של המגישה.

> **הבונוס מוגש כדי לתקן ולשפר את הציון של מטלה 1** (Exercise 01, המצגת [israel-tech-presentation](https://github.com/shenhavsuliman/israel-tech-presentation)).

מבוסס על תרגיל הכיתה: [L09-evals-translation-loop](https://github.com/shenhavsuliman/L09-evals-translation-loop).

**הסיכום והמסקנות: [evals.md](evals.md).**

## מה הורחב
6 טקסטים (אחד בעברית, מעגל HE→EN→FR→HE) · 11 רמות רעש (0%–50% בקפיצות של 10, אותיות ומילים) · 3 זרעים לכל מעגל · **198 מעגלים מתוכננים, 182 נמדדו** (16 נחסמו במסנן הבטיחות, כולם ברעש 40%–50%) · 40 תיוגים אנושיים · סף cosine שנבחר בנימוק · שני מבחני A/B · ביקורת 10/90.

## תוצאות בקצרה
- **רעש מילים הורס מהר:** כבר ב-20% השופט נותן 1/5 בכל המעגלים, בזמן ש-cosine עוד 0.62.
- **גם בלי רעש יש פיזור:** אותו טקסט שלוש פעמים קיבל מהשופט 1, 3 ו-4 – לכן חזרות.
- **סף cosine:** 0.944, באמצע בין התרגום השבור הגבוה ביותר (0.937) לתרגום הטוב הבא (0.951). אף תרגום שבור לא עובר, אבל 5 מ-9 הטובים נפסלים – cosine מתאים רק כמסנן ראשון.
- **A/B שני – שופט sonnet מול haiku:** הסכמה עם התיוג (סבב 1) 1.00 מול 0.93, p = 0.126 – היתרון לא הוכח, ו-haiku זול פי 14.
- **10/90 (חלוקת העלות בין המוצר לבדיקה):** 84% מהעלות היא בדיקה, אבל במדגם שנמדד לפי תפקיד היא רק כ-25% מהדקות ו-30% מטוקני הקלט.
- **עקביות התיוג:** 36/40 (90%), kappa 0.71 (הסכמה בניכוי מקריות) – אותה מתייגת בשני סבבים בהפרש של שבוע (test-retest), לא שני אנשים. אחרי תיקון גלוי של שורה אחת: 37/40, kappa 0.78. מול סבב 2 הדיוק של sonnet הוא 0.90 והסף 0.944 נשאר בעלות המינימלית – סעיף 6 ב-[evals.md](evals.md).

## צילומי מסך וגרפים
**הריצה (קטעים נבחרים מהפלט; הפלט המלא ב-[runs](runs)): ניסוי מקדים, הריצה המלאה עם החסימות, ומבחן ה-A/B השני:**

![run](docs/run-bonus.png)

**איכות מול רעש, ממוצע ± סטיית תקן:**

![noise](results/noise-A.png)

**בחירת הסף:**

![threshold](results/threshold.png)

## מבנה
```
texts/t1..t6            ששה טקסטים (t6 בעברית), שמות בדויים
noise.py                רעש אותיות/מילים, כולל מקלדת ומילים בעברית
run_loop.py             198 מעגלים, 4 במקביל, שמירה מיידית והמשך אחרי הפסקה
plot.py                 גרף ממוצע ± סטיית תקן
make_human.py           דפי תיוג בלי ציונים: human_a.csv, human_b.csv, human-sheet.md (40 שורות)
threshold.py            סריקת ספי cosine 0.60–0.99 מול התיוג, FP (שבור שעבר) / FN (טוב שנפסל), רגישות למשקל, המלצה
agreement.py            אחוז הסכמה ו-Cohen's kappa בין שני סבבי התיוג
round2_check.py         האם הסף ומבחן השופטים מחזיקים גם מול סבב 2
rejudge.py, ab_judge.py מבחן A/B שני: אותם תרגומים, שופט haiku במקום sonnet
ab_test.py              מבחן permutation מתרגיל הכיתה (ab_judge.py משתמש בפונקציה שלו)
role_usage.py           טוקנים ודקות לפי תפקיד (מוצר מול בדיקה), על מדגם
llm.py, judge_tools.py   קריאת claude -p נקייה; cosine ו-Levenshtein
versions/, .claude/     ההנחיות של המתרגמים והשופט
results/                A.csv, A-judge-haiku.csv, blocked.csv, ab.md (שני המבחנים), ab-judge.md, ab-class.md, threshold.md, agreement.md, round2-check.md, role-usage.md, גרפים
runs/                   log-A.jsonl (כל טקסט ביניים), פלטי הטרמינל
```

## הרצה
דרוש: Python 3.10 ומעלה, uv, ו-Claude Code מותקן ומחובר (`run_loop.py` ו-`rejudge.py` קוראים ל-`claude -p`, וזה צורך מכסה או עולה כסף).

```powershell
uv run run_loop.py --version A --texts t6   # ניסוי מקדים
uv run run_loop.py --version A              # הכל; הרצה חוזרת משלימה חסרים
uv run plot.py --version A
python make_human.py                        # רק בניסוי חדש; עוצר אם כבר יש תיוג
uv run threshold.py
python rejudge.py
python ab_judge.py
python agreement.py
uv run --with matplotlib round2_check.py
uv run role_usage.py                        # 48 קריאות
```

## שימוש בבינה מלאכותית
הקוד, הריצות וקבצי הסיכום נעשו בעזרת Claude Code, לפי ההנחיות שבחוברת השיעור. התיוג האנושי (40 שורות) נעשה על ידי המגישה.
