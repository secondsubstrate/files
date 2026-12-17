"""Build retellings.csv and screening.csv from the saved texts (PROTOCOL.md sections 3-4).

Each included text gives one row; the passage is cut out of texts/<id>.txt between a start and an end
phrase, so it is verbatim by construction (whitespace normalised). test_q036.py checks it again.

Usage: python3 build_table.py
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# id, outlet (no journalist names), kind, date (of the quoted edition; first editions in notes), url, author_text, start, end, notes
ROWS = [
    ("C01", "PsyArXiv preprint of the survey (the authors)", "preprint", "2024-11-07",
     "https://doi.org/10.31234/osf.io/keq7w", "yes",
     "the median probability estimate that any long-term", "from the structure of a preserved brain.",
     "Abstract; identical wording in the PLOS ONE abstract (2025-06-24)."),
    ("C02", "neurobiology.substack.com (blog of a survey author)", "blog", "2024-11-18",
     "https://neurobiology.substack.com/p/how-likely-is-brain-preservation", "yes",
     "The median estimate was 41%.", "one peak at around 75%.",
     "Quotes the latter part of Q14 just before this passage."),
    ("C03", "The Guardian (The Observer archive)", "news", "2024-12-01",
     "https://www.theguardian.com/science/2024/dec/01/with-brain-preservation-nobody-has-to-die-meet-the-neuroscientist-who-believes-life-could-be-eternal", "no",
     "A newly published survey of 300 neuroscientists", "will prove possible.",
     "Interview with the first author; the sentence is in the journalist's voice. Reprinted by the Taipei Times (3 December 2024)."),
    ("C04", "Psychology Today (blog)", "news", "2024-12-03",
     "https://www.psychologytoday.com/us/blog/your-internet-brain/202412/we-still-dont-know-what-memories-are-made-of", "no",
     "Only 40 percent of those surveyed agreed", "static snapshot of brain structure.\"",
     "The agreement question (Q5) had 45.6% agree or strongly agree in both the preprint and the article."),
    ("C05", "IFLScience", "news", "2024-12-12",
     "https://www.iflscience.com/can-we-live-forever-how-digitizing-the-connectome-could-preserve-us-indefinitely-77130", "quote",
     "But the median probability (the average", "was about 40 percent.",
     "Quotation of the first author in an interview (direct speech)."),
    ("C07", "preservinghope.substack.com (blog of a survey author)", "blog", "2025-03-03",
     "https://preservinghope.substack.com/p/the-memory-decoding-challenge", "yes",
     "We found the typical neuroscientist believes", "could eventually be uploaded",
     ""),
    ("C08", "IFLScience", "news", "2025-06-26",
     "https://www.iflscience.com/can-a-brain-be-preserved-and-uploaded-neuroscientist-survey-reveals-surprising-40-percent-probability-that-yes-it-could-79775", "no",
     "The median answer provided by the neuroscientists surveyed", "potentially enabling full restoration of memory and consciousness.",
     "Headline: 'Neuroscientist Survey Reveals \"Surprising\" 40 Percent Probability That Yes, It Could'. Reposted by Lifeboat News (2025-06-27)."),
    ("C09", "Futurism", "news", "2025-06-29",
     "https://futurism.com/neoscope/neuroscientists-memories-dead-brains", "no",
     "In addition, about 40 percent of those surveyed", "the entire brain of the deceased.",
     "Syndicated on Yahoo News. Same text gives 70.7 percent for the 70.5% agreement figure."),
    ("C10", "Gizmodo", "news", "2025-06-30",
     "https://gizmodo.com/this-survey-asked-neuroscientists-if-memories-can-be-extracted-from-the-dead-heres-what-they-said-2000622267", "no",
     "suggests that most neuroscientists believe that memory has a physical basis", "emulate a human brain.",
     "Later in the same article: 'the median answer was around a 40% probability' (decoding) and 'again around 40%' (emulation, glossed as uploading a person's brain). Copied by digitalgroundmedia.com."),
    ("C11", "Medical Xpress", "news", "2025-06-30",
     "https://medicalxpress.com/news/2025-06-neuroscientists-steadfastly-uncertain-brain-encodes.html", "no",
     "Participants estimated a 40% median probability", "available beforehand.",
     "Previous sentence gives Q14 as 41% with the bimodal distribution."),
    ("C12", "Science News Today", "news", "2025-07-04",
     "https://sciencenewstoday.org/what-are-memories-made-of-if-even-neuroscientists-cant-agree", "no",
     "Respondents gave a median estimate of 41% probability", "decoded from an ASC-preserved brain.",
     ""),
    ("C13", "LessWrong (user post)", "blog", "2025-07-06",
     "https://www.lesswrong.com/posts/57RHfyshWcJnPmgcv/neuroscientist-survey-says-p-brain-preservation-works-is", "no",
     "~40% median probability that whole brain emulation", "(ie. a static snapshot)",
     "Post title: 'Neuroscientist survey says P(brain preservation works) is substantial'."),
    ("C14", "News-Medical", "news", "2025-08-21",
     "https://www.news-medical.net/news/20250821/Neuroscientists-split-on-whether-memories-can-be-extracted-from-preserved-brains.aspx", "no",
     "the median probability estimate was 40% for the question", "electrophysiological properties.",
     "Earlier in the same article: Q14 at 41% with the bimodal distribution."),
    ("C15", "preservinghope.substack.com (blog of a survey author)", "blog", "2025-12-16",
     "https://preservinghope.substack.com/p/according-to-doctors-how-feasible", "yes",
     "We found the typical respondent believed", "could eventually be uploaded",
     "Later: 'the scientists weren't being directly asked about revival, just about memory retention and the possibility of using preserved brains to possibly create emulations'."),
    ("C16", "PLOS ONE, physicians' survey (same authors)", "journal", "2026-05-20",
     "https://doi.org/10.1371/journal.pone.0348216", "yes",
     "In a recent survey of neuroscientists, the median respondent", "at least one potential revival method",
     "Date of the quoted journal edition; the same sentence is in the medRxiv preprint (posted 8 December 2025). Discussion: 'the 40% probability that preservation could retain neural information as suggested by neuroscientists'."),
    ("C17", "Popular Mechanics", "news", "2026-01-14",
     "https://www.popularmechanics.com/science/a69989900/upload-your-brain", "no",
     "A recent survey of neuroscientists found that 40 percent think", "decode long-term memories from it.",
     "Summary box: 'A neuroscientist survey shows that 40 percent think it might be possible to preserve a human brain'. Later: emulation 'at 40 percent'."),
    ("C18", "JapanTalkback (kantenna.com)", "news", "2026-02-05",
     "https://kantenna.com/topic/whole-brain-emulation-memory-after-death-eternal-life", "no",
     "The median probability they gave for \"whole brain emulation\"", "was 40%",
     "Headline: 'Whole Brain Emulation: 40% of Neuroscientists Believe Memories Survive Death'. The body also gives Q14 41% and Q18 62% correctly."),
    ("C38", "Forensic Sciences review (two survey authors among five)", "journal", "2025-04-17",
     "https://doi.org/10.3390/forensicsci5020016", "yes",
     "experts in neuroscience provided subjective probability estimates averaging 40%", "at least some long-term memories",
     "Cites the preprint (ref. 1). The mean of Q14 is 45.6; its median is 41."),
    ("C43", "preservinghope.substack.com (short fiction by a survey author)", "blog", "2025-09-03",
     "https://preservinghope.substack.com/p/id-accepted-losing-my-husband-until", "yes",
     "The first formal survey of neuroscientists", "chance of eventually enabling uploading,",
     "A story set in the future that cites the real 2024 survey (link in the original). Linkpost on LessWrong (same day), where a reader comment checked this sentence against the study."),
    ("C47", "PNAS, global survey of neuroscientists' philosophical views", "journal", "2026-07-15",
     "https://doi.org/10.1073/pnas.2610776123", "no",
     "our results align with recent 40% probability estimates for mind reading", "expert emulation estimates)",
     "Read at PubMed Central (PMC13389498). Compares its own share agreeing with uploading with the 62% median of Q18."),
    ("C44", "MINT Research newsletter (summary of C24)", "news", "2026-08-28",
     "https://mintresearch.org/newsletters/yinai/2026-08-28/", "no",
     "Surveys by Zeleznikow-Johnston and colleagues gave a median 40% probability among neuroscientists", "retains long-term memories",
     "Same sentence gives the physicians' typical 25% for revival."),
    ("C24", "LessWrong (linkpost by a survey author)", "blog", "2026-08-27",
     "https://www.lesswrong.com/posts/nhL92v8hpfFpbyb3q/brain-preservation-as-existential-risk-reduction", "yes",
     "When my colleagues and I ran surveys on neuroscientists", "the median answer was 40%.",
     "Linkpost of a preservinghope.substack.com essay."),
    ("C25", "Cryonics Society (summary of C24)", "blog", "2026-09-03",
     "https://cryonicssociety.org/could-cryonics-reduce-the-danger-of-ai", "no",
     "He cites surveys in which neuroscientists gave a median 40% probability", "in a well-preserved brain,",
     ""),
    ("C30", "Discover (republished from IFLScience, physicians' survey story)", "news", "2026-11-18",
     "https://www.discovermagazine.com/reviving-a-preserved-human-brain-may-sound-far-fetched-but-doctors-estimate-a-25-5-percent-chance-49980", "no",
     "In 2025, a survey of neuroscientists revealed", "probability it would work,",
     "Date of the quoted Discover edition; first published by IFLScience on 2026-11-06 with the same sentence (link to C08 on '40 percent probability')."),
    ("C29", "talkred.com", "news", "2026-11-09",
     "https://talkred.com/2026/11/could-preserved-human-brains-one-day-return-u-s-doctors-put-the-odds-at-a-stunning-25-5", "no",
     "It follows a 2025 survey in which neuroscientists", "such an effort could work.",
     "'such an effort' refers to preserving dying patients for future revival."),
    ("C31", "Wisevoter", "news", "2026-11-18",
     "https://wisevoter.com/world/us/2026/11/19/physicians-doubt-brain-preservation-revival-survey", "no",
     "A survey of neuroscientists estimated a 40 percent probability", "brain revival would work.",
     "In a timeline box. Byline 18 November 2026 (ET), page marked updated 19 November."),
]

# Saved texts that do not meet PROTOCOL.md section 4, with the reason.
SCREENED_OUT = {
    "C06": "The Times (2024): paywalled, text not retrieved.",
    "C19": "State of Brain Emulation Report 2025: no number from this survey.",
    "C20": "Asimov Press: no number from this survey.",
    "C21": "Allen Institute: no number from this survey.",
    "C22": "Gizmodo (physicians' survey): no number from the neuroscientists' survey.",
    "C23": "Epocrates (physicians' survey): no number from the neuroscientists' survey.",
    "C26": "MIT McGovern: no number from this survey.",
    "C27": "New Humanist (also Eurozine): cites the 2125 timeline and the physicians' 25.5%, not 40/41/62.",
    "C28": "IFLScience (physicians' survey story): original of C30, same sentence; counted once (C30, whose saved text has no link markup inside the sentence).",
    "C32": "The Quiet Breakthrough (physicians' survey): no number from the neuroscientists' survey.",
    "C33": "Cryonics Society FutureNews index page: no number in the retrieved part.",
    "C34": "Nature Reviews Electrical Engineering (digital twin brains): no number from this survey.",
    "C35": "BMC Medical Ethics 2026: cites the physicians' 25.5% only.",
    "C36": "Practitioner forecasts of biostasis (arXiv 2507.17274): 40/41/62 figures belong to its own survey.",
    "C37": "Neurons Are All You Need (arXiv 2611.00186): cites the article without a number.",

    "C39": "PNAS 2026 global survey: publisher page not retrievable; read at PubMed Central and counted as C47.",
    "C40": "IJMS 2026: no number from this survey in the retrieved part.",
    "C41": "LessWrong 'Nectome: all that I know': 40% figures unrelated to this survey.",
    "C45": "CryoDAO project page: gives a 40% median, but the date of that passage could not be established (project initiated 20.8.2024; page undated).",
    "C46": "Taipei Times: reprint of C03 (same sentence); counted once.",
    "C48": "LessWrong linkpost of C43 (same story); counted once.",
    "C42": "medRxiv preprint of C16: same sentence; counted once (C16).",
}


def norm(s):
    return " ".join(s.split())


def text(cid):
    with open(os.path.join(HERE, "texts", cid + ".txt"), encoding="utf-8") as f:
        return norm(f.read())


def cut(t, start, end):
    i = t.find(norm(start))
    if i < 0:
        raise ValueError(f"start not found: {start!r}")
    j = t.find(norm(end), i)
    if j < 0:
        raise ValueError(f"end not found: {end!r}")
    return t[i:j + len(norm(end))]


def context(t, passage, width=600):
    i = t.find(passage)
    return t[max(0, i - width // 2): i + len(passage) + width // 2]


def build():
    rows = []
    for cid, outlet, kind, date, url, author, start, end, notes in ROWS:
        t = text(cid)
        p = cut(t, start, end)
        rows.append({"id": cid, "outlet": outlet, "kind": kind, "date": date, "url": url,
                     "author_text": author, "passage": p, "context": context(t, p), "notes": notes})
    return rows


def main():
    rows = build()
    cols = ["id", "outlet", "kind", "date", "url", "author_text", "passage", "notes"]
    with open(os.path.join(HERE, "retellings.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(HERE, "coding_input.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "outlet", "date", "passage", "context"],
                           extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    included = {r["id"] for r in rows}
    cands = list(csv.DictReader(open(os.path.join(HERE, "candidates.csv"))))
    with open(os.path.join(HERE, "screening.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "url", "included", "reason"])
        for c in cands:
            if c["id"] in included:
                w.writerow([c["id"], c["url"], "yes", ""])
            else:
                w.writerow([c["id"], c["url"], "no", SCREENED_OUT[c["id"]]])
    print(len(rows), "retellings;", len(cands) - len(rows), "screened out")


if __name__ == "__main__":
    main()
