"""Scope widened to ages 0-30 (Sofia, 2026-10-24): update Claude's screening proposals.

Takes proposals_2026-10-23.tsv, re-opens records excluded only for age, and adds proposals for
records new in the 2026-10-24 search (or newly relevant under the young-adult terms).
Entries in NEW override earlier proposals for the same record.

Usage: python3 -I screening/proposals_update_2026-10-24.py
Output: screening/proposals_2026-10-24.tsv
"""
import csv, pathlib
from collections import Counter

HERE = pathlib.Path(__file__).parent
TAG = " [re-opened 2026-10-24: scope now 0-30]"

# old age-excluded record -> category under the new scope
REOPEN = {
    'R0442': 'C_clinical', 'R0178': 'A_realworld', 'R0114': 'A_realworld', 'R0103': 'C_clinical', 'R0073': 'A_realworld',
    'R0055': 'A_realworld', 'R0210': 'C_clinical', 'R0234': 'C_clinical', 'R0303': 'C_clinical', 'R0261': 'A_realworld',
    'R0069': 'B_paradigm', 'R0137': 'B_paradigm', 'R0037': 'A_realworld', 'R0046': 'D_experimental', 'R0490': 'A_realworld',
    'R0438': 'D_experimental', 'R0420': 'D_experimental', 'R0393': 'C_clinical', 'R0387': 'C_clinical', 'R0374': 'C_clinical',
    'R0362': 'A_realworld', 'R0334': 'C_clinical', 'R0358': 'C_clinical', 'R0293': 'C_clinical', 'R0245': 'A_realworld',
    'R0282': 'C_clinical', 'R0214': 'C_clinical', 'R0222': 'B_paradigm', 'R0233': 'C_clinical', 'R0193': 'C_clinical',
    'R0198': 'C_clinical', 'R0212': 'C_clinical', 'R0115': 'C_clinical', 'R0133': 'D_experimental', 'R0136': 'C_clinical',
    'R0071': 'B_paradigm', 'R0082': 'C_clinical', 'R0090': 'C_clinical', 'R0091': 'C_clinical', 'R0101': 'C_clinical',
    'R0129': 'C_clinical', 'R0010': 'A_realworld', 'R0015': 'C_clinical', 'R0030': 'C_clinical', 'R0066': 'C_clinical',
    'R0338': 'A_realworld', 'R0292': 'A_realworld', 'R0363': 'C_clinical',
}

T = "include only if IGD vs controls or a severity-fMRI association is reported"
NEW = [
    # previously excluded for age, now needing a closer look
    ('R0134', 'maybe', 'C_treatment', f'Mindfulness trial in IGD: {T}'),
    ('R0058', 'maybe', 'C_treatment', f'Aerobic-training trial in IGD: {T}'),
    ('R0092', 'maybe', 'C_treatment', f'Approach-bias trial in IGD: {T}'),
    ('R0011', 'maybe', 'C_treatment', 'Pooled IGD treatment trials: include only if a severity-fMRI association is reported'),
    ('R0111', 'maybe', 'C_clinical', 'IGD and reactive aggression: VBM; check whether any fMRI analysis'),
    ('R0126', 'exclude', 'exposure', 'TV characters used as feedback stimuli; no screen exposure'),
    ('R0258', 'maybe', 'A_realworld', 'Childhood Pokemon experience, fMRI in adults: check age and whether this counts as exposure'),
    # real-world use, continuous or group
    ('R0201', 'include', 'A_realworld', 'Self-reported social media use and neural self/peer-judgement responses, ages 11-21, longitudinal outcomes'),
    ('R1592', 'include', 'A_realworld', 'Passive smartphone sensing (unlock duration) vs sgACC rest FC, college students'),
    ('R1766', 'maybe', 'A_realworld', 'Mobile sensing features predicting vmPFC-amygdala rest FC, first-year students; check which features are screen use'),
    ('R1535', 'include', 'A_realworld', 'Problematic smartphone use (SAS-SV) vs static/dynamic rest FC, young adults'),
    ('R1749', 'include', 'A_realworld', 'Rest networks vs problematic smartphone use and EMA-measured use, young adults'),
    ('R1753', 'include', 'A_realworld', 'Problematic social media use (BSMAS) vs ALFF, university students'),
    ('R1527', 'include', 'A_realworld', 'Problematic smartphone and social media use vs rest ICA networks, n=59'),
    ('R1492', 'include', 'A_realworld', 'Mobile phone problem use vs rest graph metrics (+DTI), n=81'),
    ('R1486', 'include', 'A_realworld', 'Smartphone addiction symptoms vs loss-aversion task fMRI'),
    ('R1439', 'include', 'A_realworld', 'Problematic smartphone use and cognitive-fatigue task fMRI, n=81 adults; check age'),
    ('R1433', 'include', 'A_realworld', 'Social media use levels and concurrent EEG-fMRI, young male adults (fMRI part in scope)'),
    ('R1694', 'include', 'A_realworld', 'Internet Addiction Test vs rest FC/ALFF (+VBM), healthy males'),
    ('R1447', 'maybe', 'A_realworld_age', 'Problematic internet use and DMN hubs, ages 20-69: check mean age / results for 30 and under'),
    ('R1509', 'maybe', 'A_realworld', 'Online shopping addiction tendency from rest FC: is online shopping in the exposure scope?'),
    ('R1490', 'maybe', 'A_realworld', 'Action anticipation fMRI vs real-world e-sports proficiency; check whether gaming amount is tested'),
    ('R1740', 'include', 'A_realworld', 'Long-term violent gamers vs controls, virtual vs real violence video fMRI'),
    ('R1658', 'include', 'A_realworld', 'Excessive violent-game users vs controls, emotional picture fMRI'),
    ('R1636', 'include', 'A_realworld', 'Video gamers vs non-gamers, probabilistic learning fMRI'),
    ('R0285', 'include', 'A_realworld', 'Action video game players vs non-players, Posner cueing fMRI'),
    ('R1676', 'include', 'A_realworld', 'Action video game experts vs amateurs, insula FC (+GMV)'),
    ('R1594', 'include', 'A_realworld', 'E-sports experience vs rest local FC'),
    ('R1452', 'include', 'A_realworld', 'Professional gamers vs controls, network FC (+structure)'),
    ('R1473', 'include', 'A_realworld', 'Action video gamers vs non-gamers, structurally constrained FC'),
    ('R1521', 'maybe', 'A_realworld', 'Gaming expertise, whole-brain modelling; check whether an empirical fMRI group comparison is reported'),
    ('R1673', 'maybe', 'A_realworld', 'RTS game experience and visual perceptual learning; check for fMRI'),
    ('R1760', 'maybe', 'A_realworld', 'No abstract. Media multitasking and attention switching, college students; check modality'),
    # in-scanner social media / short-video paradigms
    ('R1553', 'include', 'B_paradigm', 'Personalised vs generic TikTok videos in scanner; problematic-use questionnaire'),
    ('R1470', 'include', 'B_paradigm', 'Short-video viewing in scanner, cognitive-control deactivation (+MRS)'),
    ('R1497', 'maybe', 'B_paradigm', 'Short-video viewing reward responses; check for exposure association'),
    ('R1606', 'include', 'B_paradigm', 'Mock Weibo microblog reposting task, university students'),
    # acute / multi-week exposure experiments
    ('R1731', 'include', 'D_experimental', '6 weeks of internet video-game play, cue fMRI before/after, university students'),
    ('R1763', 'include', 'D_experimental', 'Randomised multi-week violent vs non-violent game play, go/no-go fMRI, males 18-29'),
    ('R1670', 'include', 'D_experimental', '5 days of online gaming vs TV drama vs no exposure, cue-reactivity fMRI'),
    ('R1646', 'include', 'D_experimental', '2 months of Super Mario play vs passive control, reward fMRI'),
    ('R0412', 'include', 'D_experimental', '4 weeks videogame practice vs control, rest FC, young females'),
    ('R1588', 'include', 'D_experimental', 'Gaming vs other break activities before n-back fMRI'),
    ('R1537', 'include', 'D_experimental', 'Acute violent vs non-violent GTA V play + cumulative violent game exposure, action simulation fMRI'),
    ('R1767', 'include', 'D_experimental', '72 h smartphone restriction, cue-reactivity fMRI, young adults'),
    ('R1526', 'maybe', 'D_experimental', '5 days of 8 h/day TV watching vs none; check whether fMRI outcomes are reported'),
    ('R1693', 'maybe', 'D_experimental', 'Complex video game training; check whether there is a no-game control'),
    ('R1718', 'maybe', 'D_experimental', 'Space Fortress training, two strategies compared; no screen-exposure contrast'),
    ('R1729', 'maybe', 'D_experimental', 'Space Fortress training strategies; no screen-exposure contrast'),
    ('R1663', 'maybe', 'D_experimental', 'Violent vs non-violent version of the same game during scanning (content manipulation)'),
    ('R1587', 'maybe', 'other', 'Violent success events during in-scanner gameplay; no exposure contrast'),
    ('R0565', 'maybe', 'other', 'No abstract. Brain activation while watching video games'),
    # clinical case-control (internet gaming disorder, internet addiction, problematic smartphone use)
    ('R1746', 'include', 'C_clinical', 'Smartphone addiction vs controls, rest fMRI (+VBM), emerging adults'),
    ('R1437', 'include', 'C_clinical', 'Problematic vs non-problematic smartphone use, rest global signal topography'),
    ('R1469', 'include', 'C_clinical', 'Problematic smartphone use vs controls, amygdala rest FC'),
    ('R1634', 'include', 'C_clinical', 'Excessive smartphone users vs controls, facial emotion task fMRI'),
    ('R1503', 'include', 'C_clinical', 'Excessive vs non-excessive smartphone users, cue-reactivity fMRI, ML classification'),
    ('R1488', 'include', 'C_clinical', 'Gaming content from social media, IGD vs controls, task fMRI'),
    ('R1674', 'include', 'C_clinical', 'Problematic internet use vs controls, monetary incentive task'),
    ('R1427', 'include', 'C_clinical', 'Problematic internet use vs controls, rest FC after negative mood induction'),
    ('R1432', 'include', 'C_clinical', 'Internet addiction vs controls, hippocampal static/dynamic FC, young adults'),
    ('R1467', 'include', 'C_clinical', 'Depressed patients with vs without internet addiction (+HC), fALFF; check age'),
    ('R1579', 'include', 'C_clinical', 'Internet addiction vs controls, amygdala FC (+DTI)'),
    ('R1725', 'include', 'C_clinical', 'Internet addicts vs controls, guessing task (reward/loss)'),
    ('R1713', 'include', 'C_clinical', 'Internet addiction vs controls, Stroop fMRI'),
    ('R1706', 'include', 'C_clinical', 'Internet addiction vs controls, error monitoring (Stroop)'),
    ('R1747', 'maybe', 'C_clinical_language', 'College students with internet game addiction, video-cue fMRI; Chinese-language article?'),
    ('R1685', 'include', 'C_clinical', 'MMORPG addicts vs controls, avatar/self-reference fMRI'),
    ('R1711', 'include', 'C_clinical', 'Pathological computer game players vs controls, dot-probe cue reactivity'),
    ('R1721', 'include', 'C_clinical', 'IGA, remitted and controls, cue-induced craving fMRI'),
    ('R1709', 'include', 'C_clinical', 'IGA + nicotine dependence vs controls, cue fMRI'),
    ('R1697', 'include', 'C_clinical', 'IGD college students vs controls, go/no-go with gaming distraction'),
    ('R1696', 'include', 'C_clinical', 'IGD vs controls, go/no-go response inhibition and error processing'),
    ('R1690', 'include', 'C_clinical', 'IGD vs controls, go/no-go'),
    ('R1667', 'include', 'C_clinical', 'IGD vs controls, risk-taking fMRI'),
    ('R1661', 'include', 'C_clinical', 'IGD vs controls, probability discounting ICA'),
    ('R1662', 'include', 'C_clinical', 'IGD vs controls, insula/NAcc rest FC'),
    ('R1683', 'include', 'C_clinical', 'IGD vs controls, amygdala FC (+GMD), adults'),
    ('R1684', 'include', 'C_clinical', 'IGD vs controls, executive control network rest FC and Stroop'),
    ('R1679', 'include', 'C_clinical', 'IGD vs controls, executive-reward network rest FC'),
    ('R1668', 'include', 'C_clinical', 'IGD vs controls, VTA-NAcc rest FC'),
    ('R1653', 'include', 'C_clinical', 'IGD vs controls, rest graph metrics'),
    ('R1657', 'include', 'C_clinical', 'IGD vs controls, risky decision-making fMRI, young adults'),
    ('R1761', 'exclude', 'conference_abstract', 'Conference abstract of R1657'),
    ('R1675', 'include', 'C_clinical', 'IGD vs controls, insula rest FC, young adults'),
    ('R1648', 'include', 'C_clinical', 'IGD vs controls, VS rest FC; craving behavioural intervention (sample may overlap R1675)'),
    ('R1654', 'include', 'C_clinical', 'IGD vs controls, ALFF; craving behavioural intervention'),
    ('R1632', 'include', 'C_clinical', 'IGD vs internet gambling vs controls, rest FC'),
    ('R1645', 'include', 'C_clinical', 'IGD vs controls, DMN FC and mood, college students'),
    ('R1611', 'include', 'C_clinical', 'IGD +/- depression vs controls, ACC subregion FC, young males'),
    ('R1620', 'include', 'C_clinical', 'IGD-depression comorbidity: longitudinal survey + rest FC + intervention'),
    ('R1635', 'include', 'C_clinical', 'IGD vs controls, addiction Stroop ICA networks'),
    ('R1637', 'include', 'C_clinical', 'IGD vs nicotine dependence vs controls, DLPFC rest FC'),
    ('R1638', 'include', 'C_clinical', 'IGD vs AUD vs controls, hippocampal FC (+volume)'),
    ('R1643', 'include', 'C_clinical', 'IGD vs recreational vs low-frequency gamers, cognitive control and reward fMRI'),
    ('R1650', 'include', 'C_clinical', 'IGD vs recreational users vs controls, delay/probability discounting fMRI'),
    ('R1651', 'include', 'C_clinical', 'IGD vs controls, delay discounting ICA'),
    ('R1664', 'include', 'C_clinical', 'IGD vs controls, cue reactivity ventral/dorsal striatum'),
    ('R1603', 'include', 'C_clinical', 'IGD vs recreational users, cue craving before/after deprivation, gender'),
    ('R1610', 'include', 'C_clinical', 'Internet gamers, cue fMRI before/after 30 min gaming, gender (severity association)'),
    ('R1622', 'include', 'C_clinical', 'IGD vs recreational users, FC during gaming and forced break'),
    ('R1581', 'include', 'C_clinical', 'IGD active vs recovered at 1 year, cue-craving fMRI'),
    ('R1590', 'include', 'C_clinical', 'IGD vs controls, ICA networks during cue reactivity'),
    ('R1591', 'include', 'C_clinical', 'IGD vs recreational users, probability discounting ICA + graph'),
    ('R1596', 'include', 'C_clinical', 'IGD vs controls, OFC rest FC and impulsivity'),
    ('R1600', 'include', 'C_clinical', 'IGD vs recreational users, ReHo, sex interaction'),
    ('R1607', 'include', 'C_clinical', 'IGD vs recreational users, DMN spectral DCM'),
    ('R1612', 'include', 'C_clinical', 'IGD vs controls by sex, ALFF/FC'),
    ('R1571', 'include', 'C_clinical', 'IGD vs controls, core network FC/EC and personality'),
    ('R1575', 'include', 'C_clinical', 'IGD vs recreational users, ReHo MVPA + spDCM'),
    ('R1584', 'include', 'C_clinical', 'IGD vs recreational users, rest graph metrics'),
    ('R1546', 'include', 'C_clinical', 'Severe IGD vs controls, stop-signal fMRI, college students'),
    ('R1557', 'include', 'C_clinical', 'IGD vs controls, stop-signal ICA, young men'),
    ('R1559', 'include', 'C_clinical', 'IGD vs controls, reward processing phases'),
    ('R1582', 'include', 'C_clinical', 'IGD vs controls, longitudinal dorsal striatal FC, young males'),
    ('R1549', 'include', 'C_clinical', 'IGD vs recreational users (n=418), striatal FC'),
    ('R1552', 'include', 'C_clinical', 'IGD vs controls, longitudinal striatal FC'),
    ('R1558', 'include', 'C_clinical', 'IGD high/low impulsivity vs controls, seed FC'),
    ('R1565', 'include', 'C_clinical', 'IGD vs recreational users (n=337), frontostriatal FC and severity'),
    ('R1567', 'include', 'C_clinical', 'IGD rest connectome predictive modelling'),
    ('R1568', 'include', 'C_clinical', 'IGD vs controls, seed FC + HRV during gameplay, young males'),
    ('R1570', 'include', 'C_clinical', 'Regular gamers vs gaming-naive (cross-sectional + longitudinal), cue reactivity'),
    ('R1576', 'include', 'C_clinical', 'Gamers vs controls, cue reactivity, IGD scores, deprivation'),
    ('R1542', 'include', 'C_clinical', 'IGD vs controls, sequential risk-taking fMRI'),
    ('R1545', 'include', 'C_clinical', 'IGD vs controls, OFC/IFG rest FC and risk-taking'),
    ('R1550', 'include', 'C_clinical', 'IGD vs recreational users, cue-craving CPM'),
    ('R1530', 'include', 'C_clinical', 'IGD vs recreational users, delay discounting easy/hard'),
    ('R1534', 'include', 'C_clinical', 'IGD vs controls (n=333), dynamic co-activation patterns'),
    ('R1506', 'include', 'C_clinical', 'IGD vs controls, fALFF/ReHo + molecular architecture'),
    ('R1507', 'include', 'C_clinical', 'IGD vs TUD vs controls, dynamic co-activation patterns'),
    ('R1477', 'include', 'C_clinical', 'IGD vs TUD vs controls, DAN ICA'),
    ('R1478', 'include', 'C_clinical', 'IGD vs recreational users, instrumental learning fMRI'),
    ('R1484', 'include', 'C_clinical', 'IGD vs controls, degree centrality + FC'),
    ('R1494', 'include', 'C_clinical', 'IGD vs TUD vs controls, FC during brief abstinence'),
    ('R1504', 'include', 'C_clinical', 'IGD vs controls, dynamic inter/intrahemispheric FC'),
    ('R1426', 'include', 'C_clinical', 'IGD vs controls, ACC circuits static/dynamic/directed FC'),
    ('R1429', 'include', 'C_clinical', 'IGD vs controls, FC deviation subtypes'),
    ('R1428', 'include', 'C_clinical', 'IGD vs controls (n=784, ages 17-32), FC graph classifier'),
    ('R1442', 'include', 'C_clinical', 'IGD vs controls, MFG FC + glymphatic marker and sleep'),
    ('R1446', 'include', 'C_clinical', 'IGD vs recreational users, cue-craving with intrinsic reward'),
    ('R1460', 'include', 'C_clinical', 'IGD vs recreational users by sex, DC/ReHo after abstinence'),
    ('R1445', 'include', 'C_clinical', 'IGD vs controls, spectral DCM'),
    ('R0367', 'include', 'C_clinical', 'IGA smokers vs non-smokers vs controls, PCC rest FC'),
    ('R1755', 'maybe', 'C_clinical', 'Instagram/smartphone addiction and reward fMRI, Malaysian students; institutional report or thesis?'),
    ('R1751', 'maybe', 'C_clinical', 'No abstract. IGD severity from rest features (MVPA)'),
    ('R1773', 'maybe', 'C_clinical', 'No abstract. Prefrontal network dynamics during gameplay across IGD severity; check modality (fNIRS?)'),
    # treatment trials
    ('R1514', 'maybe', 'C_treatment', f'Mindfulness RCT in adults with IGD: {T}'),
    ('R1465', 'maybe', 'C_treatment', f'Mindfulness RCT, IGD + depression: {T}'),
    ('R1495', 'maybe', 'C_treatment', f'Approach bias modification RCT: {T}'),
    ('R1480', 'maybe', 'C_treatment', f'Approach bias modification RCT: {T}'),
    ('R1443', 'maybe', 'C_treatment', f'Approach bias modification RCT: {T}'),
    ('R1471', 'maybe', 'C_treatment', f'Light therapy RCT: {T}'),
    ('R1424', 'maybe', 'C_treatment', f'Treatment-outcome CPM across IGD interventions: {T}'),
    ('R1540', 'maybe', 'C_treatment', f'Retrieval-extinction training in IGD: {T}'),
    ('R1523', 'maybe', 'C_treatment', f'tDCS RCT in IGD: {T}'),
    ('R1528', 'maybe', 'C_treatment', 'Group counselling for internet addiction: check whether fMRI is reported'),
    # AI terms added later on 2026-10-24 (scope question: what counts as AI exposure?)
    ('R1861', 'maybe', 'B_paradigm', 'Engaging with AI: in-scanner 5-min co-creative dialogue with ChatGPT, children 6-7 vs adults, network FC. Proposed include as an in-scanner AI paradigm'),
    ('R1895', 'maybe', 'D_experimental', 'Engaging with AI: pre-lecture interaction with an LLM AI instructor vs human vs none, fMRI neural alignment, students. Proposed include (check age)'),
    ('R2216', 'maybe', 'B_paradigm', 'Partly a belief paradigm: rock-paper-scissors against a humanoid robot described as having AI vs a human vs random; young adults with autism (check age)'),
    ('R2217', 'maybe', 'B_paradigm', 'Children 5-6 storytelling with an AI conversational agent; prefrontal activity, likely fNIRS (check modality)'),
    ('R2214', 'maybe', 'B_paradigm', 'Belief paradigm: participants infer the reasoning of a human vs a computer agent. The computer is a scripted program, not an AI tool people use'),
    ('R2187', 'maybe', 'B_paradigm', 'Belief paradigm: a virtual face believed to be a person vs a computer program imitates the participant. Not an AI tool people use'),
    ('R1917', 'exclude', 'modality', 'fNIRS (GenAI interactive learning)'),
    ('R1989', 'exclude', 'modality', 'EEG / fNIRS (AI-labelled artworks)'),
    # exclusions among the newly read records
    ('R1555', 'exclude', 'exposure', 'Implicit peer-liked symbols; not a social media paradigm or use measure'),
    ('R1712', 'exclude', 'exposure', 'Winning vs losing against human/computer during gameplay; no exposure contrast'),
    ('R1614', 'exclude', 'exposure', 'Responses to gaming proficiency during play; no exposure contrast'),
    ('R1616', 'exclude', 'exposure', 'SSRI effect on responses to virtual violence; no exposure contrast'),
    ('R1619', 'exclude', 'exposure', 'Flow during a game task; no exposure contrast'),
    ('R1605', 'exclude', 'exposure', 'Decoding gaming experience across game versions; no exposure contrast'),
    ('R1566', 'exclude', 'exposure', 'Emotion components during gameplay; no exposure contrast'),
    ('R1659', 'exclude', 'exposure', 'Methods paper, dynamic FC rest vs gaming'),
    ('R1519', 'exclude', 'exposure', 'Viewing gameplay videos of different genres; no exposure association'),
    ('R0254', 'exclude', 'exposure', 'Cognitive training gains predicted by modularity; not screen exposure'),
    ('R1798', 'exclude', 'off_topic', 'Journal issue editorial'),
    ('R1597', 'exclude', 'modality', 'EEG'), ('R1531', 'exclude', 'modality', 'QEEG'), ('R1752', 'exclude', 'modality', 'EEG'),
    ('R1430', 'exclude', 'modality', 'fNIRS'), ('R1525', 'exclude', 'modality', 'EEG'), ('R1544', 'exclude', 'modality', 'EEG'),
    ('R1613', 'exclude', 'modality', 'EEG'),
]


def main():
    rows = {r['rec_id']: r for r in csv.DictReader(open(HERE / 'proposals_2026-10-23.tsv'), delimiter='\t')}
    for rid, cat in REOPEN.items():
        r = rows[rid]
        rows[rid] = {**r, 'proposal': 'include', 'category': cat, 'reason': r['reason'] + TAG}
    for rid, r in list(rows.items()):
        if r['category'].endswith('_age'):
            rows[rid] = {**r, 'proposal': 'include', 'category': r['category'][:-4],
                         'reason': r['reason'] + ' [age no longer an issue: scope 0-30; check mean age <= 30]'}
    for rid, p, c, why in NEW:
        rows[rid] = {'rec_id': rid, 'proposal': p, 'category': c,
                     'reason': why + (TAG if rid in rows and int(rid[1:]) <= 1423 else '')}
    with open(HERE / 'proposals_2026-10-24.tsv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['rec_id', 'proposal', 'category', 'reason'], delimiter='\t')
        w.writeheader(); w.writerows(rows.values())
    print(Counter(r['proposal'] for r in rows.values()))


if __name__ == '__main__':
    main()
