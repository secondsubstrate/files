"""Writes data/texts.csv: one row per text, verbatim quotes only, no answers.
Quotes are separated by ' | ' inside a field; check_table.py verifies each against sources/.
A field that starts with 'none:' is a description, not a quotation; only parts inside double quotes are checked."""
import csv
from pathlib import Path

ORS = "https://www.oregonlegislature.gov/bills_laws/ors/"
ROWS = [
 dict(id="DWDA", jurisdiction="Oregon",
  instrument="Oregon Death with Dignity Act, ORS 127.800-127.899 (Ballot Measure 16, 1994)",
  citation="ORS 127.800(1); 127.805(1); 127.815(1)(e), (f), (2); 127.835; 127.845; 127.870(1); 127.880; 127.897",
  status="in force", dates="Enacted by initiative 1994 (1995 c.3), in effect 1997; last amended 2023 (c.241); ORS 2025 edition",
  cert_text="Notwithstanding any other provision of law, the attending physician may sign the patient’s report of death. | Actions taken in accordance with ORS 127.800 to 127.897 shall not, for any purpose, constitute suicide, assisted suicide, mercy killing or homicide, under the law.",
  me_text="none: the Act does not mention a medical examiner, an autopsy or a death investigation",
  body_text="none: the Act says nothing about the body after death, its custody or its disposition; on timing, its request form says \"I expect to die when I take the medication to be prescribed. I further understand that although most deaths occur within three hours, my death may take longer\"",
  family_gift_text="Recommend that the patient notify next of kin; | A patient who declines or is unable to notify next of kin shall not have his or her request denied for that reason. | I have decided not to inform my family of my decision. | Counsel the patient about the importance of having another person present when the patient takes the medication | A patient may rescind his or her request at any time and in any manner without regard to his or her mental state. | No provision in a contract, will or other agreement, whether written or oral, to the extent the provision would affect whether a person may make or rescind a request for medication to end his or her life in a humane and dignified manner, shall be valid.",
  source_file="or-ors127-800-899.txt", source_url=ORS + "ors127.html",
  status_url="https://www.oregon.gov/oha/PH/PROVIDERPARTNERRESOURCES/EVALUATIONRESEARCH/DEATHWITHDIGNITYACT/Pages/ors.aspx"),
 dict(id="OAR-333-009", jurisdiction="Oregon",
  instrument="Oregon Health Authority rules: Reporting Requirements of the Oregon Death with Dignity Act, OAR 333-009-0000 to 333-009-0030",
  citation="OAR 333-009-0010(1), (2); 333-009-0030(1), (4)",
  status="in force", dates="Adopted 1997 (temporary), 1998; 333-009-0000 and 0010 last amended 2023 (PH 42-2023)",
  cert_text="Within 10 calendar days of a patient’s ingestion of lethal medication obtained pursuant to the Act, or death from any other cause, whichever comes first, the attending physician shall complete the “Oregon Death with Dignity Act Attending Physician Interview” form | Access to death certificate information shall be in accordance with OAR 333-011-0096 pursuant to ORS 432.121.",
  me_text="none: the rules do not mention a medical examiner, an autopsy or a death investigation",
  body_text="none: the rules say nothing about the body after death",
  family_gift_text="All information collected pursuant to ORS 127.800 to 127.897 including, but not limited to, the identity of patients, physicians and other health care providers, and health care facilities shall not be a public record",
  source_file="or-oar333-009.txt",
  source_url="https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=1224",
  status_url="https://www.oregon.gov/oha/PH/PROVIDERPARTNERRESOURCES/EVALUATIONRESEARCH/DEATHWITHDIGNITYACT/Pages/oars.aspx"),
 dict(id="ORS-146", jurisdiction="Oregon",
  instrument="Investigation of deaths (medical examiner), ORS 146.003-146.125",
  citation="ORS 146.003(3), (4), (8); 146.090(1)(a), (b), (f); 146.095(2); 146.100(3), (4); 146.103(1), (3), (4); 146.109(1); 146.117(1); 146.121(1)",
  status="in force", dates="Enacted 1973 (c.408); 146.003 last amended 2025 (c.223), 146.095 2025 (c.444); ORS 2025 edition",
  cert_text="“Cause of death” means the primary or basic disease process or injury ending life. | “Manner of death” means the designation of the probable mode of production of the cause of death, including natural, accidental, suicidal, homicidal, legal intervention or undetermined. | The medical examiner shall certify the manner and the cause of all deaths which the medical examiner is required to investigate.",
  me_text="The medical examiner shall investigate and certify the cause and manner of all human deaths: | Apparently homicidal, suicidal or occurring under suspicious or unknown circumstances; | Resulting from the unlawful use of controlled substances or the use or abuse of chemicals or toxic agents; | While not under the care of a physician during the period immediately previous to death; | The district medical examiner or an assistant district medical examiner for the county where death occurs shall be immediately notified of: | All deaths of persons admitted to a hospital or institution for less than 24 hours, although the medical examiner need not investigate nor certify such deaths. | No person having knowledge of a death requiring investigation shall intentionally or knowingly fail to make notification thereof | A medical examiner or district attorney may order an autopsy performed in any death requiring investigation. | This authorization for an autopsy shall permit the pathologist to remove and retain body tissues or organs from the deceased",
  body_text="In a death requiring an investigation, no person shall move a human body or body suspected of being human | shall take custody of or exercise control over the body | In a death requiring investigation, no person shall undress, embalm, cleanse the surface of the body or otherwise alter the appearance or the state of the body without the permission of the medical examiner or the district attorney. | No person shall bury or otherwise dispose of the body of a person whose death required investigation, without having first obtained a burial, cremation or reduction permit, or a report of death completed and signed by a medical examiner.",
  family_gift_text="Upon identifying the body, the medical examiner shall immediately attempt to locate the next of kin or responsible friends to obtain the designation of a funeral home to which the deceased is to be taken.",
  source_file="or-ors146-003-125.txt", source_url=ORS + "ors146.html", status_url=ORS + "ors146.html"),
 dict(id="ORS-432", jurisdiction="Oregon",
  instrument="Vital statistics: reports of death and disposition of remains, ORS 432.005, 432.133, 432.158, 432.163",
  citation="ORS 432.005(13), (17), (28); 432.133(1)(a), (2)(a), (b), (3), (4); 432.158(1)-(3), (6); 432.163",
  status="in force", dates="Chapter revised 2013 (c.366); 432.133 last amended 2025 (c.444); 432.158 amended 2019 (c.241); ORS 2025 edition",
  cert_text="“Medical certifier” means a physician, physician associate or nurse practitioner licensed under the laws of this state or under the laws of Washington, Idaho or California who has treated a decedent within the 12 months preceding death. | A medical certification shall be completed within 48 hours after having access to the report of death by the decedent’s primary or attending medical certifier who was in charge of the care of the patient for the illness or condition that resulted in death, except when inquiry is required under ORS chapter 146. | provided that the associate, chief medical officer or physician has access to the medical history of the case and death is due to natural causes. | When inquiry is required under ORS chapter 146, the medical examiner in the jurisdiction where death occurred or the body was found shall determine the cause and manner of death",
  me_text="except when inquiry is required under ORS chapter 146.",
  body_text="within five calendar days after death or the finding of a dead body and before final disposition | “Final disposition” means the burial, interment, cremation, reduction, removal from the state or other authorized disposition of a dead body or fetus | “Dead body” means a human body or such parts of such human body from the condition of which it reasonably may be concluded that death occurred. | shall submit written notice to the county registrar in the county in which death occurred or in which the dead body or fetus was found within 24 hours of taking possession of the dead body or fetus. | Before the final disposition of a dead body, the funeral service practitioner or person acting as a funeral service practitioner who first assumes custody of the dead body shall obtain written authorization | may authorize, with the oral consent of the medical certifier or medical examiner who is responsible for certifying the cause of death, the final disposition of the dead body | may not inter or allow interment or other disposition of human remains unless the human remains are accompanied by a permit authorizing disposition. | the extension, not to exceed 60 days,",
  family_gift_text="Human remains shall be disposed of in accordance with ORS chapter 97. | shall obtain the personal data from the next of kin or the best qualified person or source available",
  source_file="or-ors432-excerpt.txt", source_url=ORS + "ors432.html", status_url=ORS + "ors432.html"),
 dict(id="ORS-97.130", jurisdiction="Oregon",
  instrument="Right to control disposition of remains, ORS 97.130",
  citation="ORS 97.130(1), (2), (6), (7), (9)",
  status="in force", dates="Last amended 2023 (c.11); ORS 2025 edition",
  cert_text="none: the section does not mention the report of death or its cause",
  me_text="none: the section does not mention a medical examiner",
  body_text="may direct any lawful manner of disposition of the individual’s remains. | if disposition of the remains of a decedent has not been directed and authorized under this section within 10 days after the date of the death of the decedent, a public health officer may direct and authorize disposition of the remains.",
  family_gift_text="are not subject to cancellation or substantial revision | in the absence of actual notice of a contrary direction by the decedent | or if the direction is unlawful, the direction is void | A donation of anatomical gifts under ORS 97.951 to 97.982 takes priority over directions for the disposition of a decedent’s remains under this section only if the person making the donation is of a priority under subsection (1) or (2) of this section the same as or higher than the priority of the person directing the disposition of the remains.",
  source_file="or-ors097-130.txt", source_url=ORS + "ors097.html", status_url=ORS + "ors097.html"),
 dict(id="ORS-97.979-980", jurisdiction="Oregon",
  instrument="Revised Uniform Anatomical Gift Act: medical examiner and procurement organizations, ORS 97.979-97.980 (2007 c.681)",
  citation="ORS 97.953 (procurement organization); 97.979(1)-(3); 97.980(4), (7)(a), (8)",
  status="in force", dates="Enacted 2007 (c.681 §§19, 20); ORS 2025 edition; read in Q-048 for other questions",
  cert_text="none: the sections do not mention the report of death",
  me_text="if a medical examiner receives notice from a procurement organization that an anatomical gift might be available or was made with respect to a decedent whose body is under the jurisdiction of the medical examiner and a post-mortem examination is going to be performed, the medical examiner or designee shall conduct a post-mortem examination of the body or the body part in a manner and within a period compatible with its preservation for the purposes of the gift. | the medical examiner may delay the recovery of the eye or tissue until after the collection of evidence or the post-mortem examination",
  body_text="The body of a decedent under the jurisdiction of the medical examiner may not be delivered to a person for research or education unless the body is the subject of an anatomical gift. | the medical examiner and procurement organization shall cooperate in the timely removal of the body part from the decedent",
  family_gift_text="“Procurement organization” means an eye bank, organ procurement organization or tissue bank. | A medical examiner shall cooperate with procurement organizations to maximize the opportunity to recover anatomical gifts for the purpose of transplantation, therapy, research or education.",
  source_file="or-ors097-951-987.txt", source_url=ORS + "ors097.html", status_url=ORS + "ors097.html"),
 dict(id="OHA-GUIDANCE", jurisdiction="Oregon",
  instrument="Oregon Health Authority, Center for Health Statistics: \"Cause of Death: Death with Dignity\" (10/2025)",
  citation="whole document (one page)",
  status="agency guidance, not law", dates="Dated 10/2025",
  cert_text="physicians should record the underlying terminal disease as the cause of death and mark the manner of death \"natural\" on their death records/certificates. | Do NOT mention or select suicide for manner of death. | The medical certifier who certifies the death record does not need to be the prescribing physician for the patient.",
  me_text="none: the guidance does not mention a medical examiner",
  body_text="none: the guidance says nothing about the body",
  family_gift_text="none: the guidance does not mention family or anatomical gifts",
  source_file="or-oha-cause-of-death-dwda.txt",
  source_url="https://www.oregon.gov/oha/PH/BIRTHDEATHCERTIFICATES/Document%20Forms/CauseofDeathDWD.pdf",
  status_url="https://www.oregon.gov/oha/ph/providerpartnerresources/evaluationresearch/deathwithdignityact/pages/pasforms.aspx"),
 # Rows added after the second reading, on the independent notes (records kept in our working repository); see README.
 dict(id="OAR-333-011-0295", jurisdiction="Oregon",
  instrument="Oregon Health Authority vital-records rule: Authorization for Final Disposition, OAR 333-011-0295",
  citation="OAR 333-011-0295(1)",
  status="in force", dates="Adopted 1963; renumbered from 333-011-0076 effective 2014-01-01 (PH 17-2013)",
  cert_text="Obtain assurance from the attending physician that death is from natural causes and that the physician will assume responsibility for certifying to the cause of death",
  me_text="Notify the medical examiner, if the case comes within the medical examiner's jurisdiction and obtain authorization to remove the body.",
  body_text="Before removing a dead body or fetus from the place of death, the funeral director or person acting as such shall: | and receive permission to remove the body from the place of death; or",
  family_gift_text="none: paragraph (1) does not mention family or anatomical gifts",
  source_file="or-oar333-011-0295.txt",
  source_url="https://secure.sos.state.or.us/oard/viewSingleRule.action?ruleVrsnRsn=53082",
  status_url="https://secure.sos.state.or.us/oard/viewSingleRule.action?ruleVrsnRsn=53082"),
 dict(id="ORS-97.082", jurisdiction="Oregon",
  instrument="Consent for certain autopsies, ORS 97.082",
  citation="ORS 97.082(1)",
  status="in force", dates="Enacted 2003 (c.416); amended 2017 (c.151); ORS 2025 edition",
  cert_text="none: the section does not mention the report of death",
  me_text="whenever a person dies and no autopsy is ordered by a medical examiner or district attorney pursuant to ORS 146.117, an autopsy may not be conducted without the prior written consent of a person within the first applicable class of the following listed classes:",
  body_text="none: the section concerns only autopsy",
  family_gift_text="The spouse of the decedent; | Grant permission to conduct a limited autopsy and to specify what limitations are imposed upon the autopsy; or",
  source_file="or-ors097-082.txt", source_url=ORS + "ors097.html", status_url=ORS + "ors097.html"),
 dict(id="OAR-830-030-0010", jurisdiction="Oregon",
  instrument="Mortuary and Cemetery Board rule: Care of Human Remains, OAR 830-030-0010",
  citation="OAR 830-030-0010(1), (3), (4)",
  status="in force", dates="Last amended effective 2023-11-01 (MCB 2-2023)",
  cert_text="none: the rule does not mention the report of death",
  me_text="none: the rule does not mention a medical examiner",
  body_text="If human remains are to be held longer than 24 hours, the remains must, at minimum, either be embalmed or refrigerated at 36 degrees F. or less until final disposition. | All human remains must undergo final disposition within twenty calendar days after a licensed funeral establishment takes possession of the remains. | If human remains are going to be kept longer than a twenty-calendar day period due to exigent circumstances, it is the responsibility of the licensee responsible for those human remains to notify the Board",
  family_gift_text="An embalmer must not embalm human remains without obtaining written or oral permission of a person who has the right to control the disposition of the remains.",
  source_file="or-oar830-030-0010.txt",
  source_url="https://secure.sos.state.or.us/oard/viewSingleRule.action?ruleVrsnRsn=306609",
  status_url="https://www.oregon.gov/omcb/Pages/20-day-body-hold.aspx"),
]

FIELDS = ["id", "jurisdiction", "instrument", "citation", "status", "dates", "cert_text", "me_text", "body_text",
          "family_gift_text", "source_file", "source_url", "status_url", "checked"]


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
