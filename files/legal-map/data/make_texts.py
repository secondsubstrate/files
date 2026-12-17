"""Writes data/texts.csv: one row per text, verbatim quotes only, no answers.
Quotes are separated by ' | ' inside a field; check_table.py verifies each against sources/.
A field that starts with 'none:' is a description, not a quotation; only parts inside double quotes are checked."""
import csv
from pathlib import Path

ORS692 = "https://www.oregonlegislature.gov/bills_laws/ors/ors692.html"
ORS097 = "https://www.oregonlegislature.gov/bills_laws/ors/ors097.html"
DIV11 = "https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=3722"
DIV30 = "https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=3724"
ROWS = [
 dict(id="ORS-692.010", instrument="Funeral service and disposition law: definitions, ORS 692.010",
  citation="ORS 692.010(5), (6), (11)", status="in force",
  dates="Last amended 2021 (c.296); ORS 2025 edition",
  covers_text="none: the definitions do not mention embalming, preserving, fixing or perfusing a body",
  who_text="none: the section defines terms and assigns no one",
  exempt_text="none: the section sets no requirement",
  storage_text="“Final disposition” means the burial, interment, cremation, dissolution, reduction or other disposition of human remains authorized by the board by rule. | “Holding room” means a room that is located in a licensed facility for the care, storage or holding of dead human bodies prior to effecting disposition. | “Reduction” means alkaline hydrolysis, natural organic reduction and any other method of final disposition of human remains authorized by the board.",
  source_file="or-ors692.txt", source_url=ORS692),
 dict(id="ORS-692.025", instrument="Licences required: funeral service practitioner, embalmer, funeral establishment, alternative disposition facility, ORS 692.025",
  citation="ORS 692.025(1), (2)(a), (4)(a)-(d), (8)", status="in force",
  dates="Enacted 1983 (c.810); last amended 2021 (c.296); ORS 2025 edition",
  covers_text="an individual practices as an embalmer if the individual is engaged or purports to be engaged in either of the following: | The practice of disinfecting or preserving from decay dead human bodies. | supervising or otherwise controlling the transportation, care, preparation, processing and handling of dead human bodies before the bodies undergo final disposition, or before the bodies are transported out of the State of Oregon.",
  who_text="An individual may not practice as an embalmer unless the individual is licensed as an embalmer under ORS 692.105. | An individual may not practice as a funeral service practitioner unless the individual is licensed as a funeral service practitioner under ORS 692.045. | Regardless of any title used by the individual | Be licensed by the State Mortuary and Cemetery Board under ORS 692.146; | Be operated by a funeral service practitioner; | A place is a funeral establishment if the place is customarily used for the care, preparation or viewing of dead human bodies before the bodies undergo final disposition, or before the bodies are transported out of the State of Oregon. | A person may not operate an alternative disposition facility unless the facility meets the requirements of ORS 692.275.",
  exempt_text="none: the section names no exemption; exemptions are in ORS 692.040",
  storage_text="Have on the premises embalming facilities or holding room facilities meeting requirements established by the board; and | Have access to hospital or mortuary refrigeration.",
  source_file="or-ors692.txt", source_url=ORS692),
 dict(id="ORS-692.040", instrument="Application of chapter (exemptions), ORS 692.040",
  citation="ORS 692.040(1)-(3)", status="in force",
  dates="Last amended 2021 (c.296); ORS 2025 edition",
  covers_text="none: the section does not describe any act on a body",
  who_text="none: the section takes some persons out of the chapter and assigns no one",
  exempt_text="This chapter does not apply to any of the following: | A public institution, medical college, county medical society, anatomical association, college of embalming or institution approved by the State Mortuary and Cemetery Board to accept bodies for education or research purposes under ORS 97.170. | The customs or rites of any religious sect except as to the burial or other disposition of their dead. | A person who picks up dead human bodies under the direction of a licensed funeral service practitioner",
  storage_text="none: the section says nothing about storage",
  source_file="or-ors692.txt", source_url=ORS692),
 dict(id="ORS-692.275-320", instrument="Certificate of authority for other facilities for final disposition; Board rulemaking powers, ORS 692.275, 692.320(1)",
  citation="ORS 692.275(4), (6)(b); 692.320(1)(a), (c), (d)", status="in force",
  dates="692.275 last amended 2021 (c.296); 692.320 last amended 2015 (c.367, c.516); ORS 2025 edition",
  covers_text="none: the sections do not describe embalming, preserving, fixing or perfusing a body",
  who_text="A person may not operate a facility for final disposition of human remains other than a cemetery or a crematorium unless the person has a certificate of authority to do so. | The licensing of or issuance of certificates of authority for funeral service practitioners, embalmers, death care consultants, funeral establishments, crematoriums, cemeteries and other facilities for final disposition of human remains.",
  exempt_text="none: the sections name no exemption",
  storage_text="Sanitary conditions of funeral establishments, crematoriums, cemeteries, other facilities for final disposition of human remains and any location at which human remains are stored, temporarily held or processed prior to final disposition. | Related to an alternative final disposition in adopting rules regulating the alternative final disposition.",
  source_file="or-ors692.txt", source_url=ORS692),
 dict(id="ORS-97.170-200", instrument="Unclaimed bodies; institutions accepting bodies for education or research, ORS 97.170-97.200",
  citation="ORS 97.170(2), (3)(b); 97.180; 97.200(1), (2)", status="in force",
  dates="97.170 last amended 2023 (c.402); 97.180 2015 (c.651); 97.200 2021 (c.296); ORS 2025 edition",
  covers_text="may properly preserve the body upon receipt for anatomical purposes | an institution that uses a body pursuant to ORS 97.170 only for instruction on preservation of a body",
  who_text="An institution that receives a body pursuant to ORS 97.170 and that intends to use the body for ongoing research | The State Mortuary and Cemetery Board shall maintain a list of institutions that may accept or process bodies for education or research purposes. | the funeral establishment may transfer the body to an institution on the list of institutions described in subsection (2) of this section that desires the body for education or research purposes.",
  exempt_text="Notwithstanding subsection (1) of this section, an institution that uses a body pursuant to ORS 97.170 only for instruction on preservation of a body shall, upon completion of use, return the body to the funeral establishment from where the institution received the body.",
  storage_text="but may not use or dismember the body for at least 30 days after receipt. | An institution that uses a body for ongoing research pursuant to ORS 97.170 shall bury respectfully or cremate or reduce the remains upon completion of use. | the institution shall hold the cremated or reduced remains for three years after cremation or reduction",
  source_file="or-ors097-170-200.txt", source_url=ORS097),
 dict(id="OAR-830-011-0000", instrument="Mortuary and Cemetery Board rules: definitions, OAR 830-011-0000",
  citation="OAR 830-011-0000(2), (3), (24), (25), (29), (30), (49)", status="in force",
  dates="Last amended effective 2022-07-01 (MCB 1-2022)",
  covers_text="“Human Remains” mean the body of a deceased person. | “Embalming” is the process of chemically treating human remains to reduce the presence and growth of microorganisms, delay organic decomposition, and restore a decedent’s physical appearance.",
  who_text="“Refrigeration Unit” is a commercial or industrial grade refrigeration unit that is located in a hospital or funeral establishment, which may only be used by licensed facilities",
  exempt_text="none: the rule names no exemption",
  storage_text="“Final Disposition” is the burial, entombment, burial at sea, cremation, removal from the state, dissolution, natural organic reduction, or other alternative disposition as authorized by Board rule. | “Alternative Disposition” is a Board-authorized method of final disposition for human remains other than burial, entombment, burial at sea, cremation, or removal from the state, and includes dissolution and natural organic reduction. | “Alternative Disposition Facility” is a location containing equipment designed for the final disposition of human remains through alternative methods authorized by the Board including, but not limited to, dissolution and natural organic reduction. | which licensed funeral establishments use for the care, storage, or holding of human remains prior to effecting final disposition. | which may only be used by licensed facilities for the purpose of storing human remains at or below 36 degrees Fahrenheit until final disposition.",
  source_file="or-oar830-011.txt", source_url=DIV11),
 dict(id="OAR-830-030-0004-0008", instrument="Mortuary and Cemetery Board rules: scope of practice and scope of licence, OAR 830-030-0004, 830-030-0008",
  citation="OAR 830-030-0004(1)(b), (4); 830-030-0008(1)(a), (b)", status="in force",
  dates="0004 last amended effective 2016-01-01 (MCB 1-2015); 0008 effective 2012-04-01 (MCB 1-2012)",
  covers_text="Only a licensed embalmer or embalmer trainee (apprentice) may provide the necessary handling and preparation of human remains, e.g. washing, disinfecting, setting features, embalming, repair and supervising dressing.",
  who_text="supervising or otherwise controlling the care, preparation, processing and handling of human remains. | Only a licensed funeral establishment may: | Have facilities for the care and preparation, processing and handling of human remains before the remains undergo disposition; | Offer embalming, employ a licensed embalmer, have on premises either a preparation room or holding room to care for and prepare human remains;",
  exempt_text="none: the rules name no exemption",
  storage_text="have on premises either a preparation room or holding room to care for and prepare human remains",
  source_file="or-oar830-030.txt", source_url=DIV30),
 dict(id="OAR-830-030-0010", instrument="Mortuary and Cemetery Board rule: Care of Human Remains, OAR 830-030-0010",
  citation="OAR 830-030-0010(1), (3), (4)", status="in force",
  dates="Last amended effective 2023-11-01 (MCB 2-2023); read in Q-050 for other questions",
  covers_text="All human remains that will be embalmed must be disinfected by approved disinfecting solutions",
  who_text="An embalmer must not embalm human remains without obtaining written or oral permission of a person who has the right to control the disposition of the remains.",
  exempt_text="If human remains are going to be kept longer than a twenty-calendar day period due to exigent circumstances",
  storage_text="If human remains are to be held longer than 24 hours, the remains must, at minimum, either be embalmed or refrigerated at 36 degrees F. or less until final disposition. | All human remains must undergo final disposition within twenty calendar days after a licensed funeral establishment takes possession of the remains. | If human remains are going to be kept longer than a twenty-calendar day period due to exigent circumstances, it is the responsibility of the licensee responsible for those human remains to notify the Board | Once disposition has been completed, the licensee who is responsible for the human remains shall notify the Board within five calendar days after performing disposition",
  source_file="or-oar830-030.txt", source_url=DIV30),
 dict(id="OAR-830-030-0000-0040", instrument="Mortuary and Cemetery Board rules: in general; holding human remains for cremation (applied to alternative disposition facilities), OAR 830-030-0000(1), (2); 830-030-0040(2)-(4)",
  citation="OAR 830-030-0000(1), (2); 830-030-0040(2)-(4)", status="in force",
  dates="0000 last amended effective 2024-07-01 (MCB 2-2024); 0040 effective 2022-07-01 (MCB 1-2022)",
  covers_text="none: the rules do not describe embalming, preserving, fixing or perfusing a body",
  who_text="The choice of licensed facility or licensed person must be left entirely to the person with the legal right to control final disposition. | The Crematory Authority must not proceed with final disposition of human remains without first obtaining written | permission from the person who has the right to control the final disposition of the remains.",
  exempt_text="none: the rules name no exemption",
  storage_text="Alternative Disposition Facility Authorities must also comply with the requirements in this division (Division 30) applicable to the handling and tracking of human remains by Crematory Authorities. | Human remains held at a crematory that are not embalmed must be held only within a refrigerated facility in accordance with OAR 830-030-0010(1) and 830-030-0060(1).",
  source_file="or-oar830-030.txt", source_url=DIV30),
 dict(id="OAR-830-040-0000", instrument="Mortuary and Cemetery Board rule: general principles for licensed facilities, OAR 830-040-0000 (added after the second reader's notes)",
  citation="OAR 830-040-0000(2), (11)", status="in force",
  dates="Last amended effective 2022-07-01 (MCB 1-2022)",
  covers_text="none: the rule does not describe embalming, preserving, fixing or perfusing a body",
  who_text="none: subsections (2) and (11) assign duties to cemetery and crematory authorities and do not say who may preserve a body",
  exempt_text="unless exigent circumstances exist. | In such exigent circumstances, the facility must notify both the funeral service practitioner responsible for the arrangements and the office of the Board.",
  storage_text="After human remains are released to the Cemetery Authority, they must be placed in their designated grave, crypt or vault within 24 hours after taking possession unless exigent circumstances exist. | After human remains are released to the Crematory Authority, those remains must be cremated and processed within 48 hours unless exigent circumstances exist. | at the request of the cemetery or crematory, pick up and arrange for proper storage of the remains within 24 hours of notification. | Alternative Disposition Facility Authorities must comply with the requirements in this division (Division 40) applicable to Crematory Authorities and cremated remains",
  source_file="or-oar830-040.txt", source_url="https://secure.sos.state.or.us/oard/displayDivisionRules.action?selectedDivision=3725"),
]

FIELDS = ["id", "jurisdiction", "instrument", "citation", "status", "dates", "covers_text", "who_text",
          "exempt_text", "storage_text", "source_file", "source_url", "checked"]


def main():
    out = Path(__file__).resolve().parent / "texts.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in ROWS:
            w.writerow({**r, "jurisdiction": "Oregon", "checked": "2026-12-07"})
    print(f"wrote {out} ({len(ROWS)} rows)")


if __name__ == "__main__":
    main()
