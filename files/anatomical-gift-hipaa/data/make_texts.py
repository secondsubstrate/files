"""Writes data/texts.csv: one row per text, verbatim quotes only, no answers.
Quotes are separated by ' | ' inside a field; check_table.py verifies each against sources/."""
import csv
from pathlib import Path

ROWS = [
 dict(id="UAGA-2006", jurisdiction="Model act (Uniform Law Commission)",
  instrument="Revised Uniform Anatomical Gift Act (2006), last revised or amended 2009, with comments",
  citation="Sections 2(3), 2(18), 4, 8(a), 8(g), 9(a), 11(a)(1), 11(i), 14(h), 16(b), 23(a); comment to section 4",
  status="model act, not law", dates="Approved July 2006; amended 2008 and 2009; enacted with changes by most states",
  object_text="“Anatomical gift” means a donation of all or part of a human body to take effect after the donor’s death for the purpose of transplantation, therapy, research, or education. | “Part” means an organ, an eye, or tissue of a human being. The term does not include the whole body.",
  death_text="in the absence of an express, contrary indication by the donor, a person other than the donor is barred from making, amending, or revoking an anatomical gift of a donor’s body or part | an anatomical gift of a decedent’s body or part for purpose of transplantation, therapy, research, or education may be made by any member of the following classes of persons who is reasonably available, in the order of priority listed",
  other_text="a hospital; accredited medical school, dental school, college, or university; organ procurement organization; or other appropriate person, for research or education | The terms “transplantation”, “therapy”, “research” and “education” are not defined in this [act]. | Research is a process of testing and observing, the goal of which is to obtain generalizable knowledge | decedent’s body or part is not used for transplantation, therapy, research, or education, custody of the body or part passes to the person under obligation to dispose of the body or part | A person may charge a reasonable amount for the removal, processing, preservation, | If a donor who is an unemancipated minor dies, a parent of the donor who is | are superior to the rights of all others with respect to the part. | disclosure of the post-mortem examination results or other information received from the",
  source_file="uaga-2006-ulc.txt",
  source_url="https://www.uniformlaws.org/HigherLogic/System/DownloadDocumentFile.ashx?DocumentFileKey=021749ee-b7d6-884f-029f-d6e45c22a20c&forceDialog=0",
  status_url="https://www.uniformlaws.org/committees/community-home?CommunityKey=015e18ad-4806-4dff-b011-8e1ebc0d1d0f"),
 dict(id="OR", jurisdiction="Oregon",
  instrument="Revised Uniform Anatomical Gift Act (2007 c.681), ORS 97.951-97.982; nontransplant anatomical research recovery organizations (2013 c.356), ORS 438.705-438.720",
  citation="ORS 97.953(3), (4); 97.955(1); 97.959(1), (7); 97.965(1); 97.969(1)(a), (6); 97.972(8); 97.980(1); 438.705(1), (3)(a); 438.715(1)(a)",
  status="in force", dates="ORS 97.951-97.982 enacted 2007 (c.681), last amended 2021; ORS 438.705-438.720 enacted 2013 (c.356), 438.705 amended 2025 (c.624); ORS 2025 edition",
  object_text="“Anatomical gift” means a donation of all or part of a human body to take effect after the donor’s death for the purpose of transplantation, therapy, research or education. | “Body part” means an organ, an eye or tissue of a human being. The term does not include the whole body. | “Anatomical material” means the body of a dead human or a cell, group of cells or body part taken from the body of a dead human.",
  death_text="an anatomical gift made under ORS 97.957 may be amended or revoked only by the donor in accordance with the provisions of this section and may not be amended or revoked by any other person otherwise authorized to make, amend or revoke a gift under ORS 97.963 or 97.967. | an anatomical gift of a decedent’s body or body part for purpose of transplantation, therapy, research or education may be made by any member of the following classes of persons who is reasonably available, in the following order:",
  other_text="A hospital, accredited medical school, dental school, college, university, organ procurement organization or other appropriate person, for research or education; | If a document of gift specifies only a general intent to make an anatomical gift by words such as “donor,” “organ donor” or “body donor” or by a symbol or statement of similar import, the gift may be used only for transplantation or therapy | “Nontransplant anatomical research recovery organization” means a person that engages in the recovery or distribution of anatomical material from a donor for research or education purposes other than transplanting the anatomical material or therapy. | A nontransplant anatomical research recovery organization shall maintain a record of each donor from whom the organization obtains anatomical material. The record must include: | Documentation showing that the donor donated the anatomical material for the purpose of research or education; | If a donor who is an unemancipated minor dies, a parent of the donor who is reasonably available may revoke or amend an anatomical gift of the donor’s body or body part. | the rights of the person to whom a body part passes under ORS 97.969 are superior to the rights of all others with respect to the body part. | The procurement organization may make a subsequent disclosure of the post-mortem examination results or other information received from the medical examiner only if relevant to transplantation, therapy, research or education.",
  source_file="or-ors097-951-987.txt;or-ors438-705-720.txt",
  source_url="https://www.oregonlegislature.gov/bills_laws/ors/ors097.html",
  status_url="https://www.oregonlegislature.gov/bills_laws/ors/ors438.html"),
 dict(id="CA", jurisdiction="California",
  instrument="Uniform Anatomical Gift Act, Health and Safety Code Division 7, Part 1, Chapter 3.5 (Stats. 2007, ch. 629)",
  citation="Health & Safety Code 7150.10(a)(3), (18); 7150.15; 7150.35(a), (g); 7150.40(a); 7150.50(a)(1), (f), (i); 7150.65(h); 7150.75(b); 7151.20(f); 7151.40(c)",
  status="in force", dates="Chapter repealed and added by Stats. 2007, ch. 629, in force 2008-01-01; 7150.90 last amended 2021",
  object_text="\"Anatomical gift\" means a donation of all or part of a human body to take effect after the donor's death for the purpose of transplantation, therapy, research, or education. | \"Part\" means an organ, an eye, or tissue of a human being. The term does not include the whole body.",
  death_text="in the absence of an express, contrary indication by the donor, a person other than the donor is barred from making, amending, or revoking an anatomical gift of a donor's body or part | an anatomical gift of a decedent's body or part for the purpose of transplantation, therapy, research, or education may be made by any member of the following classes of persons who is reasonably available, in the following order of priority:",
  other_text="A hospital, accredited medical school, dental school, college, university, or organ procurement organization, for research or education. | the gift may be used for transplantation, therapy, research, or education, and the gift passes in accordance with subdivision (g). | A person may charge a reasonable amount for the removal, processing, preservation, quality control, storage, transportation, implantation, or disposal of a part. | Residual anatomical materials and human remains donated to hospitals, organ procurement organizations, accredited medical schools, dental schools, colleges, or universities for educational, research, transplantation, or therapeutic use that are no longer useful or needed for those purposes | the rights of the person to which a part passes under Section 7150.50 are superior to the rights of all others with respect to the part. | If a donor who is an unemancipated minor dies, a parent of the donor who is reasonably available may revoke or amend an anatomical gift of the donor's body or part. | a report detailing the condition of the organs removed and their relationship, if any, to the cause of death.",
  source_file="ca-hsc-7150-excerpt.txt",
  source_url="https://leginfo.legislature.ca.gov/faces/codes_displayText.xhtml?lawCode=HSC&division=7.&title=&part=1.&chapter=3.5.&article=",
  status_url="https://leginfo.legislature.ca.gov/faces/codes_displayText.xhtml?lawCode=HSC&division=7.&title=&part=1.&chapter=3.5.&article="),
 dict(id="HIPAA", jurisdiction="US federal",
  instrument="HIPAA Privacy Rule (45 CFR parts 160 and 164)",
  citation="45 CFR 160.103 (covered entity, health information, individually identifiable health information, protected health information (2)(iv)); 164.502(f), (g)(4); 164.512(g)(1), (h), (i)(1)(iii)",
  status="in force", dates="Privacy Rule final 2000, amended 2002 and 2013 (50-year rule for decedents added 2013); eCFR current as of 2026-12-07",
  object_text="Health information means any information, including genetic information, whether oral or recorded in any form or medium, that: | (1) Is created or received by a health care provider, health plan, public health authority, employer, life insurer, school or university, or health care clearinghouse; and | (2) Relates to the past, present, or future physical or mental health or condition of an individual; the provision of health care to an individual; or the past, present, or future payment for the provision of health care to an individual. | With respect to which there is a reasonable basis to believe the information can be used to identify the individual.",
  death_text="A covered entity must comply with the requirements of this subpart with respect to the protected health information of a deceased individual for a period of 50 years following the death of the individual. | Regarding a person who has been deceased for more than 50 years. | If under applicable law an executor, administrator, or other person has authority to act on behalf of a deceased individual or of the individual's estate, a covered entity must treat such person as a personal representative under this subchapter, with respect to protected health information relevant to such personal representation.",
  other_text="(3) A health care provider who transmits any health information in electronic form in connection with a transaction covered by this subchapter. | Research on decedent's information. The covered entity obtains from the researcher: | Representation that the use or disclosure sought is solely for research on the protected health information of decedents; | A covered entity may use or disclose protected health information to organ procurement organizations or other entities engaged in the procurement, banking, or transplantation of cadaveric organs, eyes, or tissue for the purpose of facilitating organ, eye or tissue donation and transplantation. | A covered entity may disclose protected health information to a coroner or medical examiner for the purpose of identifying a deceased person, determining a cause of death, or other duties as authorized by law.",
  source_file="us-45cfr-160103.txt;us-45cfr-164502.txt;us-45cfr-164512.txt",
  source_url="https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-160/subpart-A/section-160.103",
  status_url="https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-E/section-164.512"),
 dict(id="COMMON-RULE", jurisdiction="US federal",
  instrument="Federal Policy for the Protection of Human Subjects (Common Rule), HHS codification",
  citation="45 CFR 46.102(e)(1), (l)",
  status="in force", dates="Revised Common Rule, general compliance date 2019-01-21; eCFR current as of 2026-12-07",
  object_text="Human subject means a living individual about whom an investigator (whether professional or student) conducting research: | Obtains, uses, studies, analyzes, or generates identifiable private information or identifiable biospecimens.",
  death_text="Human subject means a living individual",
  other_text="Research means a systematic investigation, including research development, testing, and evaluation, designed to develop or contribute to generalizable knowledge.",
  source_file="us-45cfr-46102.txt",
  source_url="https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-46/subpart-A/section-46.102",
  status_url="https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-46/subpart-A/section-46.102"),
]

FIELDS = ["id", "jurisdiction", "instrument", "citation", "status", "dates", "object_text", "death_text",
          "other_text", "source_file", "source_url", "status_url", "checked"]


def main():
    out = Path(__file__).resolve().parent / "texts.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in ROWS:
            w.writerow(dict(r, checked="2026-12-07"))
    print(f"wrote {out} ({len(ROWS)} rows)")


if __name__ == "__main__":
    main()
