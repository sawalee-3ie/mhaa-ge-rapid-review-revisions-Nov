"""Add Zhang et al. 2025 (tracker #166) to the extraction workbook as a new versioned copy.

    py tools/add_record_zhang2025.py

Reads the v6 workbook and writes v7 next to it. The v6 file is not changed, and the script
refuses to overwrite an existing v7. The record is added the way ESSIRCT1 (#162) was: one row
in Index, baseline, 1a, 1b, 1c, 1d, 1e, sa and pl, Review-queue rows for the judgement calls,
and a dated note in a 'Change log' sheet. Values, quotes and locations come from the PDF
(Report-revision/Zhang et al 2025.pdf; J Med Internet Res 2025;27:e78238). Page numbers are
the journal page numbers printed in the PDF footer.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Dataset" / "extraction_final-revised-SL_n=320 (6 are linked from 326)_v6_ESSI-RCT-1b3-cleared.xlsx"
OUT = ROOT / "Dataset" / "extraction_final-revised-SL_n=321 (6 are linked from 327)_v7_Zhang2025-added.xlsx"

RID = "ZHANGMA1"
TITLE = ("Generative AI Mental Health Chatbots as Therapeutic Tools: Systematic Review and "
         "Meta-Analysis of Their Role in Reducing Mental Health Issues")
DATE = "16 Dec 2026"
EXTRACTOR = f"manual extraction (Claude, {DATE}) - SL to verify"


def qs(*quotes: str) -> str:
    return "\n".join(f"“{x}”" for x in quotes)


# field -> (value, quotes, loc); fields not listed are recorded as both_absent
BASELINE = {
    "base.1": ("authors: Qiyang Zhang, Renwen Zhang, Yiying Xiong, Yuan Sui, Chang Tong, Fu-Hung Lin | "
               f"year: 2025 | title: {TITLE} | venue: Journal of Medical Internet Research | "
               "doi: 10.2196/78238 | publication_type: systematic review and meta-analysis",
               qs("J Med Internet Res 2025;27:e78238; doi: 10.2196/78238",
                  "submitted 29.May.2025; final revised version received 13.Nov.2025; accepted 18.Nov.2025; published 16.Dec.2025"),
               "Header p.1-2; article history (end matter)"),
    "base.2": ("CHN, USA, GBR, TUR, DEU, SGP, PAK, UKR, CAN, JPN",
               qs("Collectively, a total of 5469 participants from 11 countries and regions were involved.",
                  "Most were single-site studies, with 10 conducted in China, 6 in the United States, 3 in the United Kingdom [26,37,61], and 1 each in Turkey [52], Germany [49], Singapore [62], Pakistan [60], Ukraine [63], Canada [65], and Japan [66]."),
               "Results — Sample Characteristics, p.11"),
    "base.3": ("mixed",
               qs("A few studies embedded chatbots into structured health care (n=5)",
                  "Some studies embedded chatbots in educational settings (n=3)",
                  "Regarding delivery format, the majority (n=11) required the use of a smartphone only, 6 used only web-based platforms"),
               "Results — Technical Features and Treatment Features, p.10"),
    "base.4": ("basis: included studies in systematic review and meta-analysis | n_studies: 26 in the systematic review "
               "(5,469 participants); 14 RCTs in the meta-analysis (19 treatment-control comparisons, 44 effect sizes, N=6314)",
               qs("The narrative synthesis of 26 studies revealed",
                  "Collectively, a total of 5469 participants from 11 countries and regions were involved.",
                  "Of these, 14 RCTs (19 treatment-control comparisons, N=6314) provided sufficient data for meta-analysis"),
               "Abstract p.1; Results — Screening Procedures p.4; Sample Characteristics p.11"),
    "base.5": ("as_reported: participants aged 11 to 96 years; 21 of 26 studies focused on adults aged 18-50; one study "
               "on adolescents only and three on older adults; 13 studies on student populations | maps_10_19: True | "
               "maps_10_24: True | maps_18_24: True",
               qs("The participants’ age ranged from 11 [30] to 96 [49] years.",
                  "Meanwhile, 21 out of 26 studies (81%) from the systematic review focus on early- and middle-aged adults (18–50 y old). Only one study focused on adolescents exclusively [41], and three studies focused on older adults [48,53,66].",
                  "Exactly half of the studies [55] (n=13, including one study recruited partially students and partially nonstudents) focused on student populations"),
               "Results — Sample Characteristics, p.11"),
    "base.6": ("SR+MA", qs("Systematic Review and Meta-Analysis"), "Title"),
    "base.7": ("generative AI (LLM-based) chatbots and hybrid chatbots (rule- or retrieval-based plus generative) delivering mental health interventions",
               qs("The systematic review included studies that (1) used generative or hybrid (rule/retrieval-based and generative) AI-based chatbots to deliver interventions",
                  "Among the 26 included studies, 21 used purely GenAI and 5 used hybrid models combining generative and rule or retrieval-based approaches."),
               "Abstract p.1; Results — Technical Features, p.10"),
    "base.8": ("1a, 1b, 1d, product-landscape",
               qs("quantify the effectiveness and key moderators of these rigorously designed trials on GenAI mental health chatbots through a meta-analysis of only randomized controlled trials (RCTs)",
                  "synthesize current GenAI mental health chatbots’ technical and treatment features, research designs, and sample characteristics",
                  "The growing use of social chatbots in mental health contexts raises significant ethical concerns that cannot be overlooked."),
               "Abstract p.1; Aims of This Review p.2; Discussion — Ethical Considerations p.21"),
    "base.9": ("Negative mental health outcomes pooled in the meta-analysis: anxiety, depression, negative mood or affect, "
               "stress and loneliness (Hedges g / SMD); outcomes in the systematic review also include insomnia, social "
               "well-being (loneliness, social support), school-, language- or test-related anxiety and procedure-related "
               "anxiety; moderators (social function, human assistance, control-group type); risk of bias (ROBINS-I, RoB2); "
               "publication bias",
               qs("Interventions targeted outcomes varied, including mental health concerns (eg, depression, anxiety, insomnia, stress), social well-being (eg, loneliness, social support), school-, language-, or test-related anxiety, and anxiety related to medical procedure (eg, preoperative anxiety, hospital anxiety).",
                  "Outcomes Anxiety 19 (43.2) Depression 12 (27.3) Loneliness 1 (2.3) Negative mood or Affect 8 (18.2) Stress 4 (9.1)"),
               "Results — Treatment Features p.10; Table 2 p.11-12"),
    "base.10": ("TRUE",
                qs("1 each in Turkey [52], Germany [49], Singapore [62], Pakistan [60], Ukraine [63], Canada [65], and Japan [66]",
                   "with 10 conducted in China"),
                "Results — Sample Characteristics, p.11"),
    "base.11a": ("FALSE",
                 qs("with 10 conducted in China, 6 in the United States, 3 in the United Kingdom [26,37,61], and 1 each in Turkey [52], Germany [49], Singapore [62], Pakistan [60], Ukraine [63], Canada [65], and Japan [66]."),
                 "Results — Sample Characteristics, p.11"),
    "base.11b": ("FALSE",
                 qs("with 10 conducted in China, 6 in the United States, 3 in the United Kingdom [26,37,61], and 1 each in Turkey [52], Germany [49], Singapore [62], Pakistan [60], Ukraine [63], Canada [65], and Japan [66]."),
                 "Results — Sample Characteristics, p.11"),
    "base.12": ("systematic review of 26 quantitative studies and meta-analysis of 14 RCTs",
                qs("narratively synthesize existing GenAI mental health chatbots’ technical features, treatment and research designs, and sample characteristics through a systematic review of quantitative studies",
                   "through a meta-analysis of only randomized controlled trials (RCTs)"),
                "Abstract p.1"),
    "base.13": ("research_funder: none (no external financial support or grants) | coi_declaration: None declared",
                qs("No external financial support or grants were received from any public, commercial, or not-for-profit entities for the research, authorship, or publication of this article.",
                   "Conflicts of Interest\nNone declared."),
                "Funding section; Conflicts of Interest section, p.22"),
    "base.14": ("TRUE",
                qs("distributed under the terms of the Creative Commons Attribution License (https://creativecommons.org/licenses/by/4.0/)"),
                "License notice (end matter)"),
    "base.15": ("moderate",
                qs("The screening of titles and abstracts, as well as the full-text review, was executed by using a double-blinded methodology",
                   "We registered the protocol retrospectively during the revision process (September 18, 2025)",
                   "One main limitation of this meta-analysis is the small number of studies (n=14) included.",
                   "The results showed that 64.29% (9/14) of studies were rated as having some concerns and 35.71% (5/14) as high risk, with no study judged to be at low risk of bias."),
                "Methods — Screening p.3; Analytic Plan p.4; Abstract p.1; Risk of Bias Analysis p.19"),
}
FOCUS_18_24 = "No"

F1A = {
    "1a.1": ("estimate_type: standardized mean difference (Hedges g); multilevel random-effects model (REML) with "
             "t-based (HKSJ-equivalent) inference | point_estimate: 0.30 (SE 0.14) | ci_95: 0.004-0.59 | "
             "pi_95: -0.85 to 1.67 | p: .047 | k: 14 RCTs, 19 treatment-control pairs, 44 effect sizes, N=6314 | "
             "followup_window: mostly post-intervention (37 of 44 effect sizes had no follow-up assessment) | "
             "instrument: multiple scales across the included RCTs (anxiety, depression, negative mood or affect, "
             "stress, loneliness) | direction: positive (favours chatbot) | architecture: generative AI or hybrid chatbots only",
             qs("The overall pooled effect was 0.30 (SE 0.14), P=.047, with a 95% CI (0.004, 0.59) and 95% PI (−0.85 to 1.67) under the REML estimator.",
                "This corresponds to a small-to-moderate positive effect of chatbot-based mental health interventions compared to control groups.",
                "Without follow-up assessments 37 (84.1)"),
             "Abstract p.1; Results — Intervention Effects and Sensitivity Analyses p.13; Table 2 p.12"),
    "1a.2": ("domain: Negative mental health outcomes (overall pooled); estimate_type: SMD (Hedges g); point_estimate: 0.30; ci_95: 0.004-0.59; P=.047\n"
             "domain: Depression; estimate_type: SMD (Hedges g); point_estimate: 0.49; ci_95: 0.03-0.96; P=.04; k=12 effect sizes\n"
             "domain: Anxiety; estimate_type: SMD (Hedges g); point_estimate: 0.43; ci_95: -0.18 to 1.03; P=.15; k=19 effect sizes\n"
             "domain: Negative affect or mood (additional domain); estimate_type: SMD (Hedges g); point_estimate: 0.28; ci_95: -0.45 to 1.02; P=.39; k=8 effect sizes\n"
             "domain: Stress (distress); estimate_type: SMD (Hedges g); point_estimate: 0.10; ci_95: -0.21 to 0.41; P=.15; k=4 effect sizes\n"
             "domain: Loneliness (additional domain); one effect size, not pooled",
             qs("The pooled effect for depression (k=12) was 0.49 (SE 0.20; P=.04, 95% CI 0.03, 0.96, 95% PI −0.51, 1.54)",
                "The pooled effect for anxiety (k=19) was 0.43 (SE 0.28; P=0.15, 95% CI −0.18, 1.03",
                "The pooled effect for negative affect or mood (k=8) was 0.28 (SE=0.31; P=.39, 95% CI −0.45, 1.02",
                "The pooled effect for stress (k=4) was 0.10 (SE=0.05: P=.15, 95% CI –0.21, 0.41",
                "There is only one effect size on loneliness; therefore, we skipped subgroup analysis on this outcome.",
                "Among these, only the depression subgroup showed a statistically significant positive effect."),
             "Results — Intervention Effects and Sensitivity Analyses p.13-15; Table 3 p.13"),
    "1a.6": ("No within-session drop-off reported. The authors note differential attrition between arms above the "
             "What Works Clearinghouse threshold of 15% in some included RCTs (Chen et al. 34%; He et al. 24%).",
             qs("Second, some studies exceed 15% differential attrition between treatment and control groups, a threshold proposed by What Works Clearinghouse [98]. For instance, Chen et al [50] reported a differential attrition rate of 34% and He et al [54] reported 24 %."),
             "Discussion — Limitation, p.21"),
    "1a.12": ("Moderators (14 RCTs): social-oriented chatbots were more effective than task-oriented chatbots "
              "(task-oriented vs social-oriented SMD -0.76, P=.04, in the model with three moderators; task-oriented "
              "SMD 0.007 vs social-oriented 0.77). Human assistance (SMD -0.03, P=.91) and an active vs passive control "
              "group (SMD 0.07, P=.77) did not change the effect. By outcome, only depression was significant. Most "
              "studies were in adults aged 18-50; one focused on adolescents. 15 of 26 studies were in non-WEIRD "
              "countries; the authors report some differences between WEIRD and non-WEIRD studies in age and "
              "recruitment type but did not test cultural differences statistically.",
              qs("Within this model, social function is a strong predictor (SMD=−0.76, P=.04), whereas human assistance (SMD=−0.03, P=.91) and active versus passive control group (SMD=0.07, P=.77) did not influence the effect.",
                 "Specifically, task-oriented chatbots showed smaller effects (SMD=0.007, SE=0.06, P=.91) compared to socially oriented chatbots (SMD=0.77, SE=0.34, P=.06).",
                 "Based on Beyebach et al’s [33] WEIRD versus non-WEIRD framework, 15 out of 26 studies (58%) were conducted in non-WEIRD countries.",
                 "Results suggested that there are some systematic differences between WEIRD and non-WEIRD countries in terms of age and recruitment type.",
                 "our study did not test the effects of cultural or regulatory differences statistically."),
              "Results — Moderator Analysis p.16; Sample Characteristics p.11; Discussion p.20"),
}

F1B = {
    "1b.1": ("Generative AI (21 studies) or hybrid (5) chatbots. Delivery: smartphone only (11), web-based only (6), "
             "both (2), not specified (3). All text-based; 11 studies added voice features and 6 image-based "
             "interaction. Two used embodied virtual agents; the rest were non-embodied.",
             qs("Regarding delivery format, the majority (n=11) required the use of a smartphone only, 6 used only web-based platforms (including two web applications), 2 used both smartphone and web-based platforms and 3 studies did not specify the platform.",
                "As for interaction mode, all 26 studies used text-based interaction, with 11 studies incorporating voice features and six studies further including image-based interactions.",
                "All studies used nonembodied AI chatbots, except for two that incorporated embodied virtual agents [51,57]."),
             "Results — Technical Features, p.10"),
    "1b.2": ("approaches: cognitive behavioral therapy principles (9 of 26 studies), positive psychology (1), "
             "mindfulness (2); 14 studies did not specify a guiding theoretical model",
             qs("Nine studies explicitly incorporated cognitive behavioral therapy principles, while one drew from positive psychology [58] and two from mindfulness interventions [26,65]. However, the rest of the studies (n=14) did not specify the guiding theoretical model."),
             "Results — Treatment Features, p.10"),
    "1b.4": ("Intervention duration ranged from 20 minutes to 3 months (mean 3.63 weeks, SD 1.74). Number and "
             "structure of sessions not synthesized.",
             qs("The duration of chatbot intervention ranged from 20 minutes [59] to 3 months [56] (mean 3.63, SD 1.74 wk)."),
             "Results — Treatment Features, p.10"),
    "1b.5": ("Generative and hybrid architectures: 21 studies used purely generative AI, all based on large language "
             "models (GPT-series named in 3; LLMs combined with NLP or other AI techniques in 8); 5 used hybrid models "
             "combining generative and rule- or retrieval-based approaches. Rule-based chatbots without AI were "
             "excluded. Model autonomy and guardrails were not synthesized.",
             qs("Among the 26 included studies, 21 used purely GenAI and 5 used hybrid models combining generative and rule or retrieval-based approaches.",
                "all systems were based on large language model (LLM) architectures, within which three studies specifically used GPT-series models. In addition, eight studies integrated LLM with other AI techniques, such as natural language processing (NLP).",
                "rule-based chatbots that formulate responses to user queries through a predetermined set of rules without employing any AI algorithms or techniques were excluded"),
             "Results — Technical Features p.10; Inclusion Criteria p.2"),
    "1b.6": ("21 of 26 studies used chatbots with customized features (customization coded as user-interface "
             "options, such as changing the background color).",
             qs("Furthermore, among the 26 studies, 21 implemented AI chatbots with customized features.",
                "Studies were coded as customized if the chatbot allows users to customize the user interface, such as changing the app’s background color, etc."),
             "Results — Technical Features p.10; Data Extraction p.3"),
    "1b.8": ("Social-oriented chatbots (main function social interaction, emotional support or companionship) and "
             "task-oriented chatbots (information, exercises or specific skills) were compared; 7 of 19 treatments in "
             "the meta-analysis were social-oriented. The authors suggest relational design (empathy, warmth, social "
             "support) in conversational systems.",
             qs("Task-oriented studies were those where the chatbot’s primary function was to assist with specific tasks, such as providing information, completing exercises, or helping with specific skills (eg, learning or mental health interventions). Social-oriented studies were those where the chatbot’s primary function was to provide social interaction, emotional support, or companionship, without a specific focus on task completion or learning.",
                "Social-oriented 7 (36.8) Task-oriented 12 (63.2)",
                "developers should consider integrating relational design principles, including empathy, warmth, and social support, into conversational systems."),
             "Methods — Moderators p.4; Table 2 p.12; Discussion p.20"),
    "1b.9": ("18 of 26 studies had some human support alongside the chatbot (e.g. clinician facilitation, teacher "
             "supervision); 8 were fully autonomous. In the meta-analysis, 4 of 19 treatments had human assistance "
             "(a human introduced the chatbot or guided its use) and 15 were self-guided.",
             qs("Most studies (n=18) incorporated some form of human support alongside chatbot use, such as clinician facilitation [56] and teacher supervision [51]. In contrast, eight studies featured fully autonomous AI chatbots.",
                "Studies were coded as human assistance if they included a preparatory session where a human introduced the chatbot or if human guidance was provided during chatbot use.",
                "Purely self-guided program 15 (78.9) With human assistance 4 (21.1)"),
             "Results — Treatment Features p.10; Methods — Moderators p.4; Table 2 p.12"),
    "1b.11": ("feature: social-oriented chatbot; comparator: task-oriented chatbot; outcome: negative mental health "
              "outcomes; direction: social-oriented more effective (task-oriented SMD -0.76 relative to social-oriented, "
              "P=.04); evidence_type: meta-regression across 14 RCTs; linked_1a_record: pooled SMD 0.30\n"
              "feature: human assistance; comparator: self-guided; outcome: negative mental health outcomes; "
              "direction: no difference (SMD -0.03, P=.91); evidence_type: meta-regression across 14 RCTs",
              qs("Within this model, social function is a strong predictor (SMD=−0.76, P=.04), whereas human assistance (SMD=−0.03, P=.91) and active versus passive control group (SMD=0.07, P=.77) did not influence the effect.",
                 "this result should be interpreted cautiously given the limited number of included studies and the high heterogeneity of effects."),
              "Results — Moderator Analysis p.16; Discussion p.20"),
    "1b.13": ("comparator_type: mixed (active and passive) | description: active comparators in 28 of 44 effect sizes "
              "(alternative interventions such as bibliotherapy, psychoeducation, routine care or continued "
              "school-based support); passive in 16 of 44 (no intervention, such as waitlist); comparison groups had "
              "no chatbot features",
              qs("Control group type was coded as active if participants received an alternative intervention, such as bibliotherapy, psychoeducation, routine care, or continued school-based support. Studies were coded as passive if participants received no intervention, such as waitlist control groups.",
                 "Active 28 (63.6) Passive 16 (36.4)",
                 "the comparison group must not have chatbot features"),
              "Methods — Moderators p.4; Table 2 p.12; Abstract p.1"),
}

F1D = {
    "1d.1": ("No adverse events were synthesized from the included studies. In the discussion, the authors cite news "
             "reports of suicides linked to companion chatbots and earlier studies on emotional dependency, "
             "manipulation, privacy violations and social isolation, and note that generated responses can be "
             "unpredictable, inappropriate or harmful. These are general risks, not adverse events from the included studies.",
             qs("News reports of suicide cases linked to interaction with AI companion chatbots [90,91] highlight the urgent risks, reinforcing findings from prior studies on the dark side of AI companionship, including emotional dependency, manipulation, privacy violations, and social isolation [92,93].",
                "the generative nature of AI systems can produce responses that are unpredictable, inappropriate, or even harmful."),
             "Discussion — Ethical Considerations, p.21"),
    "1d.3": ("Unpredictable, inappropriate or harmful generated responses (general risk named by the authors; no "
             "documented failures from the included studies).",
             qs("the generative nature of AI systems can produce responses that are unpredictable, inappropriate, or even harmful."),
             "Discussion — Ethical Considerations, p.21"),
    "1d.5": ("Recommended, not evaluated: co-design with mental health professionals and users; systematic auditing "
             "and debiasing of training data; safeguards that set clear boundaries for chatbot outputs; regular "
             "evaluation against therapeutic objectives; regulatory frameworks, ethical guidelines and oversight.",
             qs("Robust regulatory frameworks, ethical guidelines, and oversight mechanisms are essential to ensure that generative AI chatbots are designed, deployed, and monitored in ways that safeguard user well-being [94,95].",
                "This involves co-designing systems with input from mental health professionals and users; conducting systematic auditing and debiasing of training datasets; establishing safeguards to clearly delineate the boundaries of chatbot outputs; and ensuring that systems are regularly evaluated against therapeutic objectives [96,97]."),
             "Discussion — Ethical Considerations, p.21"),
    "1d.10": ("Possible bias against non-WEIRD users: models trained mostly on data from WEIRD contexts may not "
              "understand or respond appropriately to cultural nuances or local dialects (authors' discussion, not a "
              "measured harm).",
              qs("Large language models are frequently trained on datasets predominantly sourced from WEIRD contexts [83].",
                 "Consequently, when these models are deployed in non-WEIRD contexts, they may not fully grasp or appropriately respond to culturally specific nuances or local dialects."),
              "Discussion — Most Interventions Took Place in WEIRD Countries, p.20"),
}

FPL = {
    "PL.1": ("Chatbots in the included studies: ChatGPT (various versions, 5 studies), Replika (4), Limbic Care (2), "
             "and one study each of Elomia, Philobot, MyAI, Virtual Coach Angela, Reading Bot, Emohaa, Amanda, XiaoE "
             "and Therabot. Studies of several chatbots used ChatGPT, Gemini and Perplexity; Typebot/D-ID Agent and "
             "EAP Talk; and GPT-3.5 Turbo and Baidu UNIT.",
             qs("Most studies used a single AI chatbot, including ChatGPT (various versions, n=5), Replika (n=4), Limbic care (n=2), and one study each for Elomia [63], Philobot [58], MyAI [62], Virtual Coach Angela [57], Reading Bot [30], Emohaa [64], Amanda [29], XiaoE [54], and Therabot [55].",
                "Three studies explored multiple AI chatbots, such as ChatGPT, Gemini, and Perplexity [60], or Typebot/ D-ID Agent and EAP Talk [51], or GPT-3.5 Turbo and Baidu UNIT [24] platform chatbot."),
             "Results — Technical Features, p.10"),
    "PL.3": ("Cultural beliefs and stigma affect willingness to seek digital support, and language and communication "
             "style affect how appropriate chatbot responses seem; training on culturally representative data and "
             "attention to local ethics and regulation may improve trust, relevance and uptake (authors' discussion).",
             qs("Cultural beliefs and stigma influence willingness to seek digital support, while differences in language and communication styles affect the perceived appropriateness of chatbot responses [85,86].",
                "Training AI systems with culturally representative data and considering local ethical and regulatory contexts may improve trust, relevance, and uptake [87]."),
             "Discussion — Most Interventions Took Place in WEIRD Countries, p.20-21"),
}

# Review-queue rows for judgement calls (field, label, note)
QUEUE = [
    ("baseline", "base.2", "Country / countries",
     "ISO codes of the countries of the 26 included primary studies. The review says 11 countries and regions but names 10; the 11th may be Hong Kong counted apart from China."),
    ("baseline", "base.3", "Setting",
     "Coded mixed: health care (5), education (3) and smartphone or web delivery among the included studies, as for other multi-setting reviews (e.g. Li et al. 2023)."),
    ("baseline", "base.5", "Population age band",
     "Ages 11 to 96, mostly 18-50; coded maps_10_19, maps_10_24 and maps_18_24 True as for Li et al. 2023 (10.7-92 years). focus_18_24 No."),
    ("baseline", "base.10", "L&MICs flag",
     "TRUE: includes studies in China, Pakistan, Turkey and Ukraine, as for Du et al. 2025 and Li et al. 2023 (both flagged TRUE)."),
    ("baseline", "base.15", "Minimal quality flag",
     "Coded moderate, as for other SR+MA records: double screening and risk of bias assessed, but protocol registered retrospectively and only 14 RCTs, none at low risk of bias."),
    ("1b", "1b.5", "Orchestration architecture",
     "Generative AI or hybrid only; the review excluded rule-based chatbots without AI. Classed GenAI for Section 4.2."),
]

SHEETS = {"baseline": BASELINE, "1a": F1A, "1b": F1B, "1d": F1D, "pl": FPL}
GATED = {"1c": "1c.1", "1e": "1e.1"}          # gated-out groups: marker in the first value cell


def last_data_row(ws) -> int:
    r = ws.max_row
    while r > 1 and ws.cell(r, 1).value in (None, ""):
        r -= 1
    return r


def append_like_previous(ws) -> int:
    """Add a row after the last record, copying the styles of that record's row."""
    src = last_data_row(ws)
    dst = src + 1
    if ws.cell(dst, 1).value not in (None, ""):
        raise SystemExit(f"{ws.title}: row {dst} is not empty")
    for c in range(1, ws.max_column + 1):
        s, d = ws.cell(src, c), ws.cell(dst, c)
        if s.has_style:
            d._style = copy.copy(s._style)
    if ws.row_dimensions[src].height:
        ws.row_dimensions[dst].height = ws.row_dimensions[src].height
    return dst


def fill_group(ws, fields: dict) -> int:
    hdr = [c.value for c in ws[1]]
    col = {h: i + 1 for i, h in enumerate(hdr) if h}
    row = append_like_previous(ws)
    ws.cell(row, col["record_id"], RID)
    ws.cell(row, col["title"], TITLE)
    n_values = 0
    field_ids = sorted({h.rsplit(" ", 1)[0] for h in col if h.endswith(" agree")})
    for f in field_ids:
        if f in fields:
            v, quotes, loc = fields[f]
            ws.cell(row, col[f"{f} value"], v)
            ws.cell(row, col[f"{f} quotes"], quotes)
            ws.cell(row, col[f"{f} loc"], loc)
            ws.cell(row, col[f"{f} agree"], "single_extractor")
            n_values += 1
        else:
            ws.cell(row, col[f"{f} agree"], "both_absent")
    if "base.5 focus_18_24" in col:
        ws.cell(row, col["base.5 focus_18_24"], FOCUS_18_24)
    unknown = set(fields) - set(field_ids)
    if unknown:
        raise SystemExit(f"{ws.title}: unknown fields {unknown}")
    return n_values


def main():
    if not SRC.exists():
        raise SystemExit(f"missing {SRC}")
    if OUT.exists() and "--force" not in sys.argv:
        raise SystemExit(f"{OUT.name} already exists; not overwriting (use --force to rebuild this v7 file only).")
    wb = openpyxl.load_workbook(SRC)
    if any(ws.cell(r, 1).value == RID for ws in wb.worksheets for r in range(1, ws.max_row + 1)):
        raise SystemExit(f"{RID} is already in the workbook.")

    total = 0
    for name, fields in SHEETS.items():
        total += fill_group(wb[name], fields)
    for name, first in GATED.items():
        ws = wb[name]
        hdr = [c.value for c in ws[1]]
        row = append_like_previous(ws)
        ws.cell(row, 1, RID)
        ws.cell(row, 2, TITLE)
        ws.cell(row, hdr.index(f"{first} value") + 1, "— gated out —")
    # sa: no South Africa content; every field both_absent with blank cells, as for ESSIRCT1
    ws = wb["sa"]
    hdr = [c.value for c in ws[1]]
    row = append_like_previous(ws)
    ws.cell(row, 1, RID)
    ws.cell(row, 2, TITLE)
    for i, h in enumerate(hdr, 1):
        if h and h.endswith(" agree"):
            ws.cell(row, i, "both_absent")

    # Review queue
    ws = wb["Review queue"]
    hdr = [c.value for c in ws[1]]
    for group, fid, label, note in QUEUE:
        row = append_like_previous(ws)
        src = {"baseline": BASELINE, "1b": F1B}[group][fid]
        vals = {"record_id": RID, "title": TITLE, "group": group, "field_id": fid, "field_label": label,
                "issue": EXTRACTOR, "agreement": "single_extractor", "consensus_value": src[0],
                "quotes": src[1], "notes": note}
        for k, v in vals.items():
            ws.cell(row, hdr.index(k) + 1, v)

    # Index
    ws = wb["Index"]
    hdr = [c.value for c in ws[1]]
    row = append_like_previous(ws)
    vals = {"record_id": RID, "EPPI ID": None, "title": TITLE, "year": 2025,
            "groups_extracted": "baseline, 1a, 1b, 1d, sa, pl", "gated_out_groups": "1c, 1e",
            "total_reported": total, "needs_human": len(QUEUE)}
    for k, v in vals.items():
        ws.cell(row, hdr.index(k) + 1, v)

    # Change log note
    log = wb.create_sheet("Change log", 0)
    log["A1"], log["B1"], log["C1"] = "date", "change", "tracker"
    log["A2"] = DATE
    log["B2"] = (
        "Added Zhang Q, Zhang R, Xiong Y, Sui Y, Tong C, Lin F-H. 2025. Generative AI mental health chatbots as "
        "therapeutic tools: systematic review and meta-analysis of their role in reducing mental health issues. "
        "J Med Internet Res 27: e78238. doi:10.2196/78238. Record ID ZHANGMA1, no EPPI ID recorded. The record "
        "was retrieved by the database searches (Ovid and Epistemonikos exports) but was not among the 320 included "
        "records. It meets the eligibility criteria (generative or hybrid chatbots; meta-analysis of 14 RCTs), so it "
        "was added as an included record on SP's decision (16 Dec 2026), as ESSIRCT1 was for #162. Its screening "
        "decision in EPPI-Reviewer was not checked. Extracted by Claude from the PDF (Report-revision/Zhang et al "
        "2025.pdf); SL to verify (6 Review-queue rows). Groups extracted: baseline, 1a, 1b, 1d, sa, pl; 1c and 1e "
        "gated out (no South Africa, SSA or implementation data; no named instruments). Counts: 321 records "
        "(327 reports). This sheet and the v7 file name are the only other changes; v6 is unchanged.")
    log["C2"] = "#166"
    log.column_dimensions["A"].width = 14
    log.column_dimensions["B"].width = 140
    log.column_dimensions["C"].width = 10
    log["B2"].alignment = openpyxl.styles.Alignment(wrap_text=True, vertical="top")
    log["A2"].alignment = openpyxl.styles.Alignment(vertical="top")
    log["C2"].alignment = openpyxl.styles.Alignment(vertical="top")
    for c in ("A1", "B1", "C1"):
        log[c].font = openpyxl.styles.Font(bold=True)

    # Codebook: keep the sheet; add no field. Save.
    wb.save(OUT)
    print(f"wrote {OUT.name}: {total} fields with values; {len(QUEUE)} review-queue rows")


if __name__ == "__main__":
    main()
