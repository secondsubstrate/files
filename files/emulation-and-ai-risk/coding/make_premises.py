"""Extraction by the worker (an AI model): writes coding/premises.csv. Each premise is a verbatim
quotation from texts/<work_id>.txt; "[…]" joins passages of the same text. Run: python3 coding/make_premises.py"""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import quotes

# (work_id, argument label, side, location, quotation)
P = [
 ("C01", "Partial emulations come before whole ones and are taken up by AI capabilities research", "risk", "Summary",
  "Creating a WBE is very hard. Therefore, it's very unlikely that a research project, unless extremely well-resourced, could reliably create a WBE very quickly (in less than five years, say)."),
 ("C01", "Partial emulations come before whole ones and are taken up by AI capabilities research", "risk", "Summary",
  "If a project makes serious partial progress towards WBEs, it will have produced artifacts (whether data, methods, apparatuses, ideas, algorithms, or running simulations) that enable one to partially emulate some powerful aspects of the human brain."),
 ("C01", "Partial emulations come before whole ones and are taken up by AI capabilities research", "risk", "Summary",
  "The AI capabilities research sector would probably succeed at expropriating those \"partial brain emulations\" and using them to accelerate AI capabilities research."),
 ("C01", "Partial emulations come before whole ones and are taken up by AI capabilities research", "risk", "Order-dependency: AGI alignment research passes through partial understanding of intelligence",
  "AI safety research that did engage publicly with AGI precursors has also failed to figure out aligned AGI. However, this research has meaningfully accelerated AI capabilities"),
 ("C01", "Gaps in brain data get filled by machine learning, which adds capability without adding humanness", "risk", "Filling in gaps with learning creates the capabilities expropriation pipeline",
  "That report later cites, for example, Lappalainen et al., 2024 and Cowley et al., 2024 as prominent recent examples of Drosophila brain emulation (though not necessarily as an endorsement of that strategy). Both of those papers trained parameters of their models based on some sort of overall functional behavior (Cowley) or on overall task performance (Lappalainen)."),
 ("C01", "Gaps in brain data get filled by machine learning, which adds capability without adding humanness", "risk", "Filling in gaps with learning creates the capabilities expropriation pipeline (quoting SOBE 2025)",
  "The most fundamental limitation is the lack of adequate functional and structural data to constrain human brain models. While future technologies may eventually provide detailed structural data through connectomics, functional data at cellular resolution will likely remain permanently out of reach due to physical and ethical constraints."),
 ("C01", "Partial emulations come before whole ones and are taken up by AI capabilities research", "risk", "Brain elements will be expropriated by AI capabilities even if they haven't been historically",
  "Indeed, apparently, there is already a company, funded to the tune of five hundred fucking million dollars, called Flourish […] One of the neuroscientists there says they […] want to do data collection across the nano, micro, and meso scales to support the discovery of the core algorithm […] of the brain. […] There is another group, Astera Neuro […] with a similar plan and similar level of funding."),
 ("C01", "Partial emulations come before whole ones and are taken up by AI capabilities research", "risk", "Brain elements will be expropriated by AI capabilities even if they haven't been historically",
  "I make no strong claim about the history of ideas flowing from brains and neuroscience to AI research. My impression is that there has not been much flow, and this is not a crux for my viewpoint."),

 ("C02", "Emulation arrives after AGI, too late to matter", "moot", "Summary",
  "Expert timelines for human brain emulation are mid-2040s at the earliest, with wide error bars, and generally are for \"simulating the brain for a few seconds\" rather than for any useful length of time."),
 ("C02", "Emulation arrives after AGI, too late to matter", "moot", "Current methods rely on slicing and imaging the brain at nanometer resolution",
  "At 10 nm isotropic resolution, 20 systems running continuously took roughly four years to scan a 500 mm³ mouse brain — 80 scope-years. A human brain is 2,400× larger, giving roughly 190,000 scope-years. Each system costs $0.5–10M, with similar maintenance costs over 3–5 years. Current costs for scanning the human brain would thus be O($100B)."),
 ("C02", "Emulation arrives after AGI, too late to matter", "moot", "Post-processing is currently a major bottleneck but is rapidly falling",
  "In the Shapson-Coe 1 mm³ human cortex dataset, expert reviewers spent over 3.5 hours per neuron correcting automated segmentation errors."),
 ("C02", "Emulation arrives after AGI, too late to matter", "moot", "Pre-AGI investments are unlikely to substantially compress this timeline",
  "Total global funding for basic neuroscience is roughly $0.5B per year […] and fewer than 500 people worldwide work specifically on brain emulation"),
 ("C02", "Emulation arrives after AGI, too late to matter", "moot", "Whole brain emulation is unlikely to predate AGI",
  "Given that I expect we'll reach AGI within the next 20 years (and probably within the next 5–10 years) there's not much overlap between AGI timelines and WBE; this basically seems to be the belief of everyone who's thought about this."),
 ("C02", "Emulation work adds almost nothing to AI progress", "moot", "Appendix A.5, Factor 1",
  "Gershman (2024) […] argues that across the standard examples, ideas have flowed predominantly from AI to neuroscience rather than the reverse, and that even CNNs — the strongest case — assumed biologically implausible weight sharing from the outset."),
 ("C02", "Emulation work adds almost nothing to AI progress", "moot", "Pre-AGI investments in whole brain emulation are unlikely to meaningfully accelerate AGI timelines",
  "Even on a generous accounting, neuroscience's contribution to AI progress is small on expectation, and furthermore WBE investments represent a small fraction of relevant neuroscience spending. As a result, the expected acceleration is probably only on the order of a day."),
 ("C02", "Emulations would be too slow and costly to help during the transition", "moot", "Emulations run at roughly human speed",
  "For comparison, the largest existing simulations run far below real-time: a 2024 simulation of 86 billion simplified neurons on 14,000 GPUs achieved roughly 1/120th real-time."),

 ("C03", "Emulation technology could feed less safe neuromorphic AI", "risk", "Why might whole brain emulation be a pressing issue? (considerations)",
  "On the other hand, as we gather this data, it seems easily possible that this would give us insight into neuroscience, and this could help us develop neuromorphic AI (AI inspired by but not wholly based on the human brain)."),
 ("C03", "Emulation technology could feed less safe neuromorphic AI", "risk", "Why might whole brain emulation be a pressing issue? (considerations)",
  "Bostrom (2014) argues that neuromorphic AI is less safe than other forms of AI."),
 ("C03", "Emulation first means two dangerous transitions instead of one", "risk", "Why might whole brain emulation be a pressing issue? (considerations)",
  "This means that overall we would have had to deal with two dangerous transitions: the development of whole brain emulation, and the development of another more capable form of AI."),
 ("C03", "Emulation gives warning and time to prepare", "safety", "Why might whole brain emulation be a pressing issue? (considerations)",
  "We are very likely to emulate the brains of simple organisms like the roundworm C. elegans before we’re able to emulate human brains. This means we’d have some warning about the arrival of whole brain emulation, giving society some time to prepare and adapt."),
 ("C03", "Speeding emulation speeds transformative AI", "risk", "Why might whole brain emulation be a pressing issue? (considerations)",
  "Doing research into whole brain emulation speeds up the arrival of whole brain emulation. Since whole brain emulation is a form of transformative AI, this research speeds up the arrival of transformative AI"),

 ("C04", "Understanding the brain helps neuromorphic AI first", "risk", "paragraph 1",
  "It seems improbable that whole brain emulation (WBE) arrives before neuromorphic AI […] because a better understanding of the brain would probably help with the development of the latter. This makes the research path to WBE likely to accelerate capabilities and reduce timelines"),
 ("C04", "An emulation-based AGI would be easier to align", "safety", "last paragraph",
  "Nonetheless, an AGI built on WBE would probably be easier to align in some ways — e.g., it may inherit human motivations."),
 ("C04", "An emulation-based AGI would be easier to align", "safety", "last paragraph",
  "Eliezer Yudkowsky has argued that emulations are probably safer even if they are unlikely"),
 ("C04", "Understanding the brain helps neuromorphic AI first", "risk", "list of safety problems",
  "Even if WBE arrives before AGI, Nick Bostrom argues we should expect a second (potentially dangerous) transition to fully synthetic AGI due to their improved efficiency over WBE."),

 ("C05", "Emulation lets humans keep pace with AI, or is itself the takeoff", "safety", "Opening remarks (Koene)",
  "whether WBE represents an alleviation of AI safety concerns by enabling humanity to keep pace with advancing AI’s cognitive and computational abilities, or alternatively whether WBE represents an exacerbating factor in the risk, such as might occur if a solitary bad actor, emulated and uploaded, were to become a hegemonic god, of sorts."),
 ("C05", "Emulation lets humans keep pace with AI, or is itself the takeoff", "risk", "Interview with Jaan Tallinn",
  "In this way, WBE advancement might trigger a takeoff in ways that AGI would not."),

 ("C06", "Simulated brains need only be relatively safer than the alternatives", "safety", "section on biophysically detailed models",
  "However, simulations need only be relatively safer than alternative paths toward artificial general intelligence for them to represent an improvement over the status quo"),
 ("C06", "Simulated brains need only be relatively safer than the alternatives", "safety", "section on biophysically detailed models",
  "Inheriting human motivations and values can be a doubleedged sword, as these may include undesirable properties like aggression and power-seeking. And takeoff could be faster than anticipated if coarser-grained simulations can accelerate subsequent steps in building the next generation of simulations."),
 ("C06", "Simulated brains need only be relatively safer than the alternatives", "safety", "section on biophysically detailed models",
  "A recent workshop identified emulation as potentially the most impactful neuroscience-related approach to AI safety, yet it also identified it as the least technically feasible"),

 ("C08", "Connectomics helps safety-relevant neuroscience more than capability-relevant neuroscience", "safety", "TL;DR",
  "Improved connectomics technology seems like it would NOT be very helpful for the project of reverse-engineering the learning algorithms implemented by various parts of the brain, particularly the neocortex."),
 ("C08", "Connectomics helps safety-relevant neuroscience more than capability-relevant neuroscience", "safety", "2. Finally, that brings us to connectomics",
  "In ML terms, if we measure tons of neuron connections in the cortex, we’re mainly measuring trained model parameters, and only indirectly getting information about how the learning algorithm built that trained model in the first place."),
 ("C08", "Connectomics helps safety-relevant neuroscience more than capability-relevant neuroscience", "safety", "TL;DR",
  "Improved connectomics technology seems like it would be very helpful for the project of reverse-engineering circuitry in the hypothalamus and brainstem that implement the “innate drives” upstream of human motivations and morality."),
 ("C08", "Connectomics helps safety-relevant neuroscience more than capability-relevant neuroscience", "safety", "2. Finally, that brings us to connectomics",
  "Recall that we already have probably hundreds of thousands of papers about how the cortex is structured, plus a connectome of 1mm³ of mouse cortex […] and a human version coming soon"),
 ("C08", "Whole-brain emulation needs understanding that gives brain-like AGI first", "risk", "1.3 The race between Whole Brain Emulation (WBE) versus other forms of AGI",
  "It seems that, in the course of trying to do WBE, we would necessarily wind up understanding brain learning algorithms well enough to build non -WBE brain-like AGI, and then presumably somebody would do so before WBE was ready to go."),
 ("C08", "Whole-brain emulation needs understanding that gives brain-like AGI first", "risk", "1.3 The race between Whole Brain Emulation (WBE) versus other forms of AGI",
  "My sense is that AI x-risk people (including me) have traditionally treated the possibility of getting WBE before AGI as desirable but unrealistic"),
 ("C08", "Connectomics helps safety-relevant neuroscience more than capability-relevant neuroscience", "safety", "1.1 The race between reverse-engineering the cortex versus reverse-engineering the hypothalamus & brainstem",
  "Almost 100% of the best researchers with a knack for AI and algorithms are focused on the cortex, striatum, and cerebellum."),

 ("C09", "Emulation first is safer than de novo AGI first", "safety", "Abstract",
  "Bostrom has previously argued that NAGI is the least safe form of the three."),
 ("C09", "Emulation first is safer than de novo AGI first", "safety", "Section 2",
  "WBE, while perhaps even messier than NAGI, inherently contains safeguards that NAGI and dnAGI do not – such as compassion and other human values (to the extent that the human being uploaded holds “human values”)."),
 ("C09", "Emulation first is safer than de novo AGI first", "safety", "Abstract",
  "the creation of dnAGI would likely be less dangerous if accomplished by WBEs than if done simply by biological humans, for a variety of reasons. One major reason is that the higher intelligence and quicker speed of thinking in the WBEs compared to biological humans could increase the chances of traversing the path through dnAGI safely."),
 ("C09", "Emulation first is safer than de novo AGI first", "safety", "Section 2",
  "Also, screening WBE for safety would be much easier than screening dnAGI for safety, since we have the fields of psychology and psychiatry that may help us diagnose antisocial tendencies in WBE."),
 ("C09", "Technology for emulation also advances neuromorphic AGI; nanoscale probes favour emulation", "risk", "Section 2",
  "For example, while WBE may be safer than dnAGI, technology that progresses us towards WBE will often also progress us towards NAGI."),
 ("C09", "Technology for emulation also advances neuromorphic AGI; nanoscale probes favour emulation", "safety", "Abstract",
  "we find that WBE is unlikely to be achieved without nanoscale neural probes, since much of the information processing in the brain occurs on the subcellular level (i.e., the nanoscale)."),
 ("C09", "Technology for emulation also advances neuromorphic AGI; nanoscale probes favour emulation", "safety", "Section 3",
  "It should be noted that Sandberg and Bostrom have argued that WBE could be achieved without nanotechnology."),

 ("C10", "Uploads first would help navigate the arrival of AGI", "safety", "AGI Safety and Whole Brain Emulation",
  "Shulman and Salamon suggested that our chances of achieving a controlled intelligence explosion are better if whole brain emulation arrives before AGI."),
 ("C10", "Uploads first would help navigate the arrival of AGI", "safety", "AGI Safety and Whole Brain Emulation",
  "A slight lead in development of WBE could provide a very large lead once WBE is reached, because WBEs could be run at 1000x or more the normal speed (if hardware is available)."),
 ("C10", "Pushing emulation technology also brings neuromorphic AI and earlier superintelligence", "risk", "AGI Safety and Whole Brain Emulation",
  "They also agreed that if humanity accelerates WBE-related technologies, this increases both the probability of WBE and the probability of (dangerous) neuromorphic AI."),
 ("C10", "Pushing emulation technology also brings neuromorphic AI and earlier superintelligence", "risk", "AGI Safety and Whole Brain Emulation",
  "Zvi Mowshowitz, who was appointed “keeper of the probabilities,” integrated participants’ opinions to estimate that the probability that neuromorphic AI would arrive before WBE was 0.85."),
 ("C10", "Pushing emulation technology also brings neuromorphic AI and earlier superintelligence", "risk", "AGI Safety and Whole Brain Emulation",
  "Before you can build a complete WBE you’ll have emulated neurons, and these are things you can play around with to observe their functioning under varying conditions"),
 ("C10", "Pushing emulation technology also brings neuromorphic AI and earlier superintelligence", "risk", "AGI Safety and Whole Brain Emulation",
  "Pushing on WBE-related tech would, if anything, cause machine superintelligence to be created sooner. All else being equal, sooner timelines would seem to decrease the probability of a win scenario."),

 ("C11", "Faster emulation as differential technology development", "safety", "Executive Summary",
  "producing a differential technology development that might lessen the risk of unaligned AGI by the presence of aligned software intelligence."),
 ("C11", "Faster emulation as differential technology development", "safety", "Executive Summary",
  "Past discussions generally assumed a lengthy timeline for WBE, whereas AGI timelines had broad uncertainty."),
 ("C11", "Faster emulation as differential technology development", "safety", "Keynote presentations: Robert McIntyre",
  "McIntyre proposes that scanning the nanoanatomy of the brain, including every synapse, is feasible and can be accomplished within a year at a cost of less than $100 million."),
 ("C11", "Emulation neuroscience might boost AGI capability", "risk", "Executive Summary",
  "There have also been concerns that the neuroscience of WBE might boost AGI capability development without helping safety, although there was no consensus on this issue."),

 ("C13", "Emulation would reduce risk but comes too late", "moot", "The Emulation Path: High Reward, Long Horizon",
  "We spoke with leading AI safety researchers, and many of them view brain emulation, if realized, as the most powerful way to reduce risk."),
 ("C13", "Emulation would reduce risk but comes too late", "moot", "The Emulation Path: High Reward, Long Horizon",
  "The human brain is the most complex system humanity has ever attempted to simulate, and even a perfect structural map would not suffice for faithful emulation."),
 ("C13", "Emulation would reduce risk but comes too late", "moot", "The Emulation Path: High Reward, Long Horizon",
  "Barring a Manhattan-Project-style mobilization, the emulation path is unlikely to yield results in time for short AGI timelines."),
 ("C13", "Emulation would reduce risk but comes too late", "moot", "The Emulation Path: High Reward, Long Horizon",
  "Alongside the Foresight Institute, we sponsored a workshop at Oxford, convening dozens of neuroscientists and tool developers."),

 ("C14", "Uploads start with human values", "safety", "paragraph 2",
  "But uploads start out with human values, and when creating a superintelligence by modifying uploads, the goal would be to not corrupt them too much in the process."),
 ("C14", "Uploads start with human values", "safety", "paragraph 3",
  "The early ways to upload brains will probably be destructive, and may be very risky. Thus the first uploads may be selected for high risk-tolerance."),
 ("C14", "Emulation technology may also serve neuromorphic AI", "risk", "last paragraphs",
  "On the other hand, it is possible that technologies that are useful for whole brain emulation would also be useful for neuromorphic AI, which is probably very unsafe, since it is not amenable to formal verification or being given explicit goals (and unlike emulations, they don't start off already having human goals)."),
 ("C14", "Emulation technology may also serve neuromorphic AI", "risk", "last paragraphs",
  "it seems plausible to me that getting better models of neurons would be useful for creating neuromorphic AIs while better brain scanning would not, and both technologies are necessary for brain uploading"),

 ("C17", "Modelling brain components gives AGI insights before a full copy", "risk", "paragraph 4",
  "Modeling the components of the human brain in order to copy them to a computer is likely to give us insights that make it easier to design AGI than it is to work out all the intricacies of copying a brain exactly."),
 ("C17", "Modelling brain components gives AGI insights before a full copy", "risk", "paragraph 1",
  "Opinions differ, but researchers tend to believe the first AGI will not be produced via WBE."),
 ("C17", "Modelling brain components gives AGI insights before a full copy", "risk", "paragraph 2",
  "Anders Sandberg predicts a median of 2064 for the year in which the technology for WBE will first be available."),
 ("C17", "Modelling brain components gives AGI insights before a full copy", "risk", "footnote 3",
  "As of 2024, Hanson believes that emulated humans […] which he calls ems […] will arrive before other forms of cheap AGI."),

 ("C19", "Uploading is simpler and fails more survivably than Friendly AI", "safety", "paragraph 4",
  "As far as I can tell, developing mind uploading via WBE is a simpler task than creating Friendly AI."),
 ("C19", "Uploading is simpler and fails more survivably than Friendly AI", "safety", "paragraph 4",
  "An augmented human intelligence may have a slower \"take-off\" than a purpose-built intelligence, but we can reasonably expect it to be much easier to ensure such a superintelligence is Friendly."),
 ("C19", "Uploading is simpler and fails more survivably than Friendly AI", "safety", "paragraph 6",
  "World B seems to me to have more survivable failure cases; if some of the uploaded individuals turn out to be sociopaths, the rest of them can stop the \"bad\" uploads from ruining civilization."),

 ("C20", "Emulation helps alignment only if AI slows down", "moot", "paragraph 3",
  "For WBE to make a significant impact on AI alignment, it would require not only an acceleration in WBE progress but also a slowdown in AI capability advances as they approach human levels or the assumption that the primary risks from AI emerge only when it substantially surpasses human intelligence."),
 ("C20", "Emulation helps alignment only if AI slows down", "moot", "paragraph 2",
  "I believe there is a non-negligible chance of success within the next decade -- perhaps exceeding 10%."),

 ("C22", "Run alignment researchers faster as uploads", "safety", "Introduction (jacobjacob)",
  "instead of making alignment researchers more productive, we \"simply\" run them faster"),
 ("C22", "Run alignment researchers faster as uploads", "safety", "Introduction (jacobjacob)",
  "we might plausibly think a human-originated upload would have a better alignment guarantee than, say, an LLM."),
 ("C22", "Shared technology tree with neuromorphic AGI", "risk", "Some unanswered questions",
  "For example, one might be concerned that the tech tree for uploading is shared with that for unaligned neuromorphic AGI. But short timelines have potentially made this argument moot."),

 ("C23", "Emulation as enhanced human labour that keeps human motivations", "safety", "section on enhanced human labor",
  "WBE is especially important because it captures some of the advantages of AI labor – i.e., brain emulations can be run very fast, copied in large quantities, etc."),
 ("C23", "Emulation as enhanced human labour that keeps human motivations", "safety", "section on enhanced human labor",
  "a key distinguishing feature of this labor is that it inherits human motivations by default."),
 ("C23", "Emulation as enhanced human labour that keeps human motivations", "safety", "section on waystations",
  "And insofar as developing a given form of enhanced human labor – e.g., whole brain emulation – might take a long time, such a pause could well be necessary."),

 ("C25", "A world with digital people has lower AI risk", "safety", "opening",
  "Digital people are more powerful than biological humans, but retain human values. We can trust their judgement as much as we trust any humans."),
 ("C25", "A world with digital people has lower AI risk", "safety", "It's easier to have a digital person in the loop",
  "Digital humans would be much cheaper to query than biological humans."),
 ("C25", "A world with digital people has lower AI risk", "safety", "What does this imply?",
  "Progress on creating digital worms hasn't been going so great, but this seems at least partially due to a lack of funding and effort."),
 ("C25", "Digital people lead to AI", "risk", "Arguments against: Digital people lead to AI",
  "Technologies required to make digital people may directly advance AI. For example, if we understand more about neuroscience and the human brain, that may lead to the discovery of better algorithms to be used in the development of AI. Some AI research is already partially informed by biology."),

 ("C32", "Uploading without reverse-engineering is unlikely, so brain-like AGI comes within a couple of years of uploads at best", "risk", "1.1",
  "For an example of what uploading without reverse-engineering would look like, I think it’s the idea that we can figure out the input-output relation of each neuron, and we can measure how neurons are connected to each other, and then at the end of the day we can simulate a human brain doing whatever human brains do."),
 ("C32", "Uploading without reverse-engineering is unlikely, so brain-like AGI comes within a couple of years of uploads at best", "risk", "1.3",
  "I figure that, if we can get a period where we do have uploads but don’t have non-upload brain-like-AGI, then this period would last at most a couple years"),
 ("C32", "Uploads without other AGI would be a good position for safety", "safety", "1.3",
  "We can run large numbers of sped-up people, and have them take their time to build aligned AGI, or whatever."),

 ("H01", "Emulation needs enough understanding of the brain to build AGI first", "risk", "The quote (Randal Koene, Brain Inspired podcast)",
  "We need to understand a heck of a lot about human brains so that we can build a testable model of a human brain that will then house Steve."),
 ("H01", "Emulation needs enough understanding of the brain to build AGI first", "risk", "last paragraph",
  "it's probably infeasible to do successful WBE without first understanding brain algorithms well enough to make AGI"),
 ("H01", "Emulation needs enough understanding of the brain to build AGI first", "risk", "Background / Context",
  "if flesh-and-blood humans have probability P of accidentally creating catastrophically-out-of-control AGIs, well, emulated human brains would do the exact same thing with the exact same probability…. Right? Well, maybe. Or it might be more complicated than that."),
]

# Side = the conclusion the premise itself supports (risk / safety / moot), not the stance of its text.
# Ten labels were changed after the independent review (the check's records in our working repository, finding 12): a
# concession or counter-consideration is labelled by what it supports, not by the argument it sits in.
SIDE_AFTER_REVIEW = {"C01-8": "moot", "C06-2": "risk", "C09-1": "risk", "C13-1": "safety", "C14-2": "risk",
                     "C17-2": "moot", "C17-3": "moot", "C17-4": "safety", "C20-2": "safety", "H01-3": "moot"}

rows, n, bad = [], {}, 0
for w, arg, side, loc, q in P:
    n[w] = n.get(w, 0) + 1
    ok = quotes.found("texts", w, q)
    bad += not ok
    if not ok:
        print("NOT FOUND", w, n[w], q[:80])
    side = SIDE_AFTER_REVIEW.get(f"{w}-{n[w]}", side)
    rows.append({"premise_id": f"{w}-{n[w]}", "work_id": w, "argument": arg, "side": side,
                 "quote": q, "location": loc, "added_by": "coder_a"})
assert max(n.values()) <= 8
if not bad:
    with open(os.path.join(HERE, "premises.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader(); wr.writerows(rows)
print(len(rows), "premises,", len(n), "works,", bad, "not found")
