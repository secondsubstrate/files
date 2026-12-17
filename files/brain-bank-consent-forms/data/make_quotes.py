"""Write data/quotes.csv: verbatim quotes from the saved form texts (sources/<id>.txt), by form and topic.

Each quote is checked against the saved text by check_table.py. part: consent = text the signer signs;
info = information pages of the same PDF.
"""
import csv
from pathlib import Path

Q = [
    # HBTRC: post-mortem authorization signed by the legal next of kin; information form in the same PDF.
    ("HBTRC", "object", "consent", "you authorize the removal, retention, use, and distribution of his/her whole brain and specimens above by the HBTRC for research purposes as has been described"),
    ("HBTRC", "signer", "info", "This HBTRC Consent Form can only be completed and signed by the Legal Next-of-Kin after the donor's death."),
    ("HBTRC", "after_death", "consent", "Although an individual can make a personal request to donate his/her brain, and related tissue, it is the surviving family member(s) or other authorized representative who has the responsibility of deciding whether the donation of these tissue specimens will be made."),
    ("HBTRC", "scope", "consent", "The tissue and information will be used mainly to study brain health and disease, but there may be other types of studies as well."),
    ("HBTRC", "scope", "info", "These investigators will use the tissue samples donated, and de-identified information about the donor, for the purpose of researching brain disorders."),
    ("HBTRC", "scope", "info", "We will store the donor's tissue samples and information indefinitely."),
    ("HBTRC", "derivative", "consent", "De-identified data collected from this research, including data from genetic studies, will be shared in scientific databases that anyone can use."),
    ("HBTRC", "derivative", "consent", "The results of research using the donated tissue, including genetic information, may be shared on public scientific websites, in scientific meetings, and in scientific journals."),
    ("HBTRC", "digital", "consent", "De-identified data collected from this research, including data from genetic studies, will be shared in scientific databases that anyone can use."),
    ("HBTRC", "sharing", "consent", "These databases will be kept for a long time and researchers around the world will use these for countless future studies."),
    ("HBTRC", "sharing", "info", "The NeuroBioBank mediates sample and information distribution from the HBTRC to qualified and approved researchers in a controlled access database."),
    ("HBTRC", "commercial", "consent", "They may also be shared with researchers at non-Partners institutions or with for-profit companies that are working with Partners researchers. The tissue will not be sold for profit. The tissue and information may be used to develop a new product or medical test to be sold."),
    ("HBTRC", "future", "consent", "researchers around the world will use these for countless future studies"),
    ("HBTRC", "withdraw", "consent", "You may withdraw your consent at any time by writing the HBTRC Director. If you do, the donor's brain will be disposed of in a manner consistent with disposal of biological material, and his/her medical information will be destroyed. However, it will not be possible to retrieve tissue and information that have already been given to researchers."),

    # MSSM: donor enrollment card (in life) + next-of-kin permission form (at death) in one package.
    ("MSSM", "object", "info", "The whole brain is retained for neuropathologic diagnosis and subsequent research."),
    ("MSSM", "object", "consent", "I offer to donate my brain/spinal cord and related specimens to the NIH Brain and Tissue Repository for research/medical education"),
    ("MSSM", "signer", "consent", "I understand that by enrolling in the registry I am giving legal consent to the donation of Brain only or Brain/Spinal cord (as specified above) in the event of my death."),
    ("MSSM", "after_death", "consent", "I understand that this document is for NBTR information and a declaration of my current intent. I may change my mind at any time. Authorization and consent for brain and tissue banking will be sought and may be given by my next of kin after my death."),
    ("MSSM", "after_death", "info", "The individual whom you identify will provide the final postmortem consent for donation."),
    ("MSSM", "after_death", "info", "Indicating your intent to participate in research on the enclosed forms is not a binding commitment. You may change your mind at any time"),
    ("MSSM", "scope", "consent", "I understand that tissue and bodily fluids may be removed and retained for diagnostic and research purposes and shared with qualified researchers."),
    ("MSSM", "scope", "info", "To promote understanding of the human brain in health and disease and brain features that govern behavior and cognition through detailed and direct study."),
    ("MSSM", "digital", "consent", "medical record(s) number will be reviewed and information retained for research purposes"),

    # BIGGS: authorization signed by the donor (if of full mental capacity) or the medical power of attorney.
    ("BIGGS", "object", "consent", "I/we do hereby authorize the removal, retention, and use of the above-named donor's postmortem brain, spinal cord, and dermal tissue as specified by the Glenn Biggs Institute for Alzheimer's & Neurodegenerative Diseases for research purposes."),
    ("BIGGS", "signer", "consent", "Signature of donor (if donor IS of full mental capacity) Date (Month Day, Year) Signature of power-of-attorney (if donor IS NOT of full mental capacity)"),
    ("BIGGS", "after_death", "info", "Since the POA is ultimately responsible for authorizing the donation, it is very important that everyone involved be aware of the donor's wishes"),
    ("BIGGS", "scope", "consent", "In the hope that this tissue donation will further the biomedical understanding of neurological diseases,"),
    ("BIGGS", "withdraw", "consent", "I/we understand I/we can revoke brain and spinal cord tissue donation authorization at any time and for any reason provided the Biggs Institute Brain Bank is informed of this decision in writing."),

    # ADNI3: template consent signed by the participant in life (and/or legal representative).
    ("ADNI3", "object", "consent", "By signing this informed consent form, you grant permission to carry out a post-mortem (after death) brain examination. To conduct this examination for diagnostic and research purposes, the brain is removed and dissected, and then the tissue is examined under a microscope and stored."),
    ("ADNI3", "signer", "consent", "You will be enrolled in the ADNI Brain Donation Program once you and/or your authorized representative have signed this consent form."),
    ("ADNI3", "after_death", "consent", "The ADNI study team will need to provide a properly signed and dated consent form before proceeding with donation."),
    ("ADNI3", "after_death", "consent", "To ensure a smooth donation process, it is essential that your family is aware and supportive of your decision to agree to brain donation."),
    ("ADNI3", "derivative", "consent", "Your tissue samples and neuropathological data will be labeled with a coded research identifier to protect your identity. Study investigators will maintain and be responsible for deciding how your data and tissue will be used for future research."),
    ("ADNI3", "scope", "consent", "Donation will allow ADNI investigators to further scientific research."),
    ("ADNI3", "scope", "consent", "You are authorizing the use of your data and biological materials for large scale, multi-center studies that will combine data from similar populations."),
    ("ADNI3", "scope", "consent", "The samples will be retained indefinitely."),
    ("ADNI3", "images", "consent", "these tests include memory and thinking tests, brain scans, biomarker tests and genetic tests"),
    ("ADNI3", "digital", "consent", "All data will be kept in locked files or secure computer servers, and only de-identified data will be shared with other researchers."),
    ("ADNI3", "digital", "consent", "This data will be entered into study databases to be used from this date and going forward. Genetic data may be made available on NIH-approved secure databases."),
    ("ADNI3", "sharing", "consent", "only de-identified data, which does not include anything that might directly identify you, will be shared with other ADNI members or with the general scientific community for research purposes"),
    ("ADNI3", "future", "consent", "Study investigators will maintain and be responsible for deciding how your data and tissue will be used for future research."),
    ("ADNI3", "withdraw", "consent", "Yes, you can withdraw from the study at any time without penalty or loss of any benefits."),

    # NBTR: participant consent signed by the donor; section 11 completed after death by the consultee/representative.
    ("NBTR", "object", "consent", "I agree that the following may be removed after my death. I understand that in some circumstances it may only be possible to collect the brain."),
    ("NBTR", "signer", "consent", "Signature of Donor:"),
    ("NBTR", "after_death", "consent", "I confirm that to the best of my knowledge, the consent to donate the tissue specified in Section 2 is still valid and that I wish the donation to Newcastle Brain Tissue Resource to go ahead."),
    ("NBTR", "scope", "consent", "I understand that by agreeing to consent to donation the tissue will be used to make a diagnosis and for ethically approved studies of neurodegenerative disease."),
    ("NBTR", "scope", "consent", "I agree to the use of the clinical data and tissue in any research agreed by the Management Committee of Newcastle Brain Tissue Resource."),
    ("NBTR", "digital", "consent", "I agree to NBTR storing the clinical data for 10 years after completion of the study and thereafter subject to further ethical review."),
    ("NBTR", "sharing", "consent", "I agree to the project data and tissue being used in research conducted outside the UK which is approved by the Management Committee of Newcastle Brain Tissue Resource."),
    ("NBTR", "commercial", "consent", "I agree to the use of the clinical data and tissue by commercial/pharmaceutical companies."),
    ("NBTR", "withdraw", "consent", "I understand that I, or my Nominated Representative (if applicable), can withdraw consent at any time before the donation has taken place without giving a reason"),

    # NBB: registration form signed by the donor (English translation for researchers), co-signed by someone near.
    ("NBB", "object", "consent", "give hereby my consent to a post mortem autopsy and the removal of the following bodily material to be stored for an indefinite period of time and to be used for scientific research."),
    ("NBB", "signer", "consent", "Donor signature:"),
    ("NBB", "after_death", "consent", "I understand that, unless he or she withdraws the consent, this consent will remain valid regardless of the time passing after its signing."),
    ("NBB", "scope", "consent", "The research projects are conducted in the field of neurological and psychiatric diseases and normal physiological functioning of the brain. This can also concern genetic research."),
    ("NBB", "images", "consent", "The Netherlands Brain Bank or a research group with an NBB-approved research project may make a MRI- scan of my brain. This happens in case of multiple sclerosis and incidentally in other cases."),
    ("NBB", "digital", "consent", "My medical records may be processed by the employees of the Netherlandse Brain Bank and stored for an indefinite period of time for future scientific research."),
    ("NBB", "sharing", "consent", "The bodily materials and anonymized extraction of the medical records (containing no identifiable data) may be distributed to research projects which have been reviewed by the Netherlands Brain Bank."),
    ("NBB", "future", "consent", "stored for an indefinite period of time for future scientific research"),
    ("NBB", "withdraw", "consent", "I understand that I can withdraw this consent at any time, without providing a reason."),
]

out = Path(__file__).resolve().parent / "quotes.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["form_id", "topic", "part", "quote"])
    w.writerows(Q)
print(f"{len(Q)} quotes -> {out}")
