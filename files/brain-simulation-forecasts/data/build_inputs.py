"""Write the input tables of Q-033 (data/*.csv) from the records below.

The records are the hand-checked inputs: each quotation was compared with the source named in the
same row on 7 December 2026 (see README_sources.md). Keeping them here, rather than editing the CSV
files by hand, keeps quoting and column order consistent. Run: python3 data/build_inputs.py
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

PRED_FIELDS = ["id", "author", "work", "date_made", "source", "locator", "quote", "kind", "scored",
               "deadline", "deadline_alt", "deadline_text", "validation_stated", "note"]

PREDICTIONS = [
    dict(id="BB05", author="IBM and EPFL (Henry Markram, Blue Brain Project)",
         work="Joint press release announcing the Blue Brain Project, 6 June 2005 (copy on phys.org)",
         date_made="2005-06-06",
         source="https://phys.org/news/2005-06-ibm-blue-gene-supercomputer-digital.html",
         locator="paragraphs 1 and 6",
         quote="Over the next two years scientists from both organizations will work together using the huge computational capacity of IBM's Blue Gene supercomputer to create a detailed model of the circuitry in the neocortex [...] The first phase of the project will be to make a software replica of a column of the neocortex.",
         kind="forecast", scored="yes", deadline="2007-06-06", deadline_text="over the next two years (from 6 June 2005)",
         validation_stated="Model to be compared with laboratory data (the release: a model 'capable of simulating brain processes [...] with a precision never before achieved').",
         note="Target read as a cellular-level model of one rat neocortical column, about 10,000 neurons. The release names neither the species nor the size; both come from the project's own account (Markram 2006, row M06a's source: 'the first version of the Blue Column, which has 10,000 neurons'). Accuracy is scored separately in M06a."),
    dict(id="M09", author="Henry Markram", work="'A brain in a supercomputer', TEDGlobal, Oxford, 22 July 2009 (TED transcript)",
         date_made="2009-07-22",
         source="https://www.ted.com/talks/henry_markram_a_brain_in_a_supercomputer/transcript",
         locator="TED transcript: opening passage (first 21 s of the talk) and closing passage (about 14:06-14:24 of the talk; caption files differ by a few seconds; the video adds about 18 s of introduction)",
         quote="Our mission is to build a detailed, realistic computer model of the human brain. [...] with this proof of concept we are now scaling the project up to reach the human brain. [...] I hope that you are at least partly convinced that it is not impossible to build a brain. We can do it within 10 years, and if we do succeed, we will send to TED, in 10 years, a hologram to talk to you.",
         kind="forecast", scored="yes", deadline="2019-07-22", deadline_text="within 10 years (from 22 July 2009)",
         validation_stated="Implied functional test: the model would 'talk to you' at TED as a hologram.",
         note="The closing passage says 'it is not impossible to build a brain', not 'a human brain'; the talk opens with the mission of a 'detailed, realistic computer model of the human brain', so the main reading is a detailed (cellular-level) model of the human brain. The hologram is a conditional illustration and is not scored. BBC News quoted him the same day as saying 'It is not impossible to build a human brain and we can do it in 10 years' (row BBC09)."),
    dict(id="MOD09", author="Dharmendra Modha (IBM Research)", work="'The Cat is Out of the Bag and BlueMatter', blog post on the SC09 results, 18 November 2009",
         date_made="2009-11-18",
         source="https://modha.org/2009/11/the-cat-is-out-of-the-bag-and-bluematter",
         locator="summary of the announcement, line 'Prediction'",
         quote="Prediction: In 2019, using a supercomputer with 1 Exaflop/s and 4PB of main memory, a near real-time human-scale simulation may become possible.",
         kind="forecast", scored="yes", deadline="2019-12-31", deadline_text="in 2019",
         validation_stated="None stated (scale and speed only).",
         note="'Human-scale' is the human cerebral cortex in the team's SC09 paper (Ananthanarayanan et al. 2009, Table 1): 2 x 10^10 neurons and 2 x 10^14 synapses; their own simulation used single-compartment neurons, about 643 times slower than real time per hertz of mean firing. Conditional on the machine ('using a supercomputer with...'), which did not exist in 2019 (the fastest, Summit, ran Linpack at 0.149 EFlop/s); the first exaflop machine was listed in June 2022. Hedged ('may'). 'Near real-time' read as at most 10 times slower than real time. Without a speed requirement the forecast is empty: Izhikevich had run a network of 10^11 neurons and almost 10^15 synapses in 2005, 50 days per simulated second (row S00). The paper's Figure 8 places the same projection at about 2018."),
    dict(id="SA12", author="Henry Markram", work="'The Human Brain Project', Scientific American 306(6), June 2012, pp. 50-55",
         date_made="2012-06",
         source="https://www.scientificamerican.com/article/human-brain-project-digital-simulation-neuron/",
         locator="section 'Brain in a Box', first and second paragraphs",
         quote="Scientists could be running the first simulations of the human brain by the end of this decade, when supercomputers will be powerful enough to support the massive number of calculations needed. [...] until, eventually, we will have a unified working model of the brain—one that reproduces it accurately from the whole brain down to the level of molecules.",
         kind="forecast", scored="yes", deadline="2019-12-31", deadline_alt="2020-12-31", deadline_text="by the end of this decade (read as end of 2019; end of 2020 as sensitivity)",
         validation_stated="None for the first simulations; the eventual model is to reproduce the brain 'accurately'.",
         note="Hedged ('could'). Print issue June 2012 (online in May). The detail required of the 'first simulations' is our reading: the article's 'brain in a box' is built the way the Blue Brain column was, while the molecular-level model is placed in the eventual future; so the main reading requires a detailed (multi-compartment) model of the whole human brain, and the loose reading counts any neuron-by-neuron simulation of the whole human brain."),
    dict(id="DIE13", author="Markus Diesmann (Forschungszentrum Jülich), with RIKEN and OIST", work="RIKEN press release 'Largest neuronal network simulation achieved using K computer', 2 August 2013",
         date_made="2013-08-02",
         source="https://www.riken.jp/en/news_pubs/research_news/pr/2013/20130802_1/",
         locator="quotation of Markus Diesmann",
         quote="If peta-scale computers like the K computer are capable of representing 1% of the network of a human brain today, then we know that simulating the whole brain at the level of the individual nerve cell and its synapses will be possible with exa-scale computers hopefully available within the next decade",
         kind="forecast", scored="yes", deadline="2023-08-02", deadline_text="within the next decade (from 2 August 2013)",
         validation_stated="None (scale only).",
         note="The decade qualifies when exascale computers would be available; the August 2023 deadline is our reading (exascale arrived in June 2022, Frontier). The simulation he refers to, a random network of 1.73 billion neurons and 10.4 trillion synapses, was called 1% of the human brain's network; by that yardstick the whole brain has about 1.04 x 10^15 synapses (applied literally to neurons it would also mean 173 billion neurons; we use the anatomical 86 billion). Main reading (ours): a model of the human brain with point neurons (the NEST model he used), at least 90% of 86 billion neurons and of 1.04 x 10^15 synapses, any speed. Loose reading: neurons only."),
    dict(id="HBPm", author="European Commission (Daniel Pasini, Policy and Programme Officer, on the Human Brain Project roadmap)",
         work="'Q&A: Daniel Pasini', Society for Neuroscience, 30 January 2014",
         date_made="2014-01-30",
         source="https://www.sfn.org/publications/latest-news/2014/01/30/qa-daniel-pasini",
         locator="answer on the HBP roadmap",
         quote="They will be designed to allow reconstruction and simulation of the whole mouse brain by 2020, and of the whole human brain by 2024.",
         kind="forecast", scored="yes", deadline="2020-12-31", deadline_text="by 2020",
         validation_stated="None stated.",
         note="'They' are the project's IT platforms. A capability claim about the project's platforms, which we cannot test directly; we score the benchmark it implies: whether a reconstruction and simulation of the whole mouse brain at the level the HBP report set (2012 report p. 41: 'biologically realistic models of the complete human brain, at least at the cellular level') has been reported by anyone. The 2012 report also envisaged models mixing detailed and simplified neurons; no such whole-mouse-brain model has been published either."),
    dict(id="HBPh", author="European Commission (Daniel Pasini, on the Human Brain Project roadmap)",
         work="'Q&A: Daniel Pasini', Society for Neuroscience, 30 January 2014",
         date_made="2014-01-30",
         source="https://www.sfn.org/publications/latest-news/2014/01/30/qa-daniel-pasini",
         locator="answer on the HBP roadmap",
         quote="They will be designed to allow reconstruction and simulation of the whole mouse brain by 2020, and of the whole human brain by 2024.",
         kind="forecast", scored="yes", deadline="2024-12-31", deadline_text="by 2024",
         validation_stated="None stated.",
         note="Same sentence as HBPm, second date. Main reading: cellular level (as the HBP 2012 report), by anyone (a benchmark, not a test of the platforms). Loose: any neuron-by-neuron simulation of the whole human brain, by anyone. The HBP was reorganised in 2015 and stopped treating whole-brain simulation as its goal; it ended in September 2023."),
    dict(id="BBP22", author="Blue Brain Project (EPFL)", work="Booklet 'What is the Blue Brain Project?' (2005-2022), published November 2022; FAQ page of the project",
         date_made="2022-11",
         source="https://bbp.epfl.ch/bbp/research/domains/bluebrain/wp-content/uploads/2022/11/BBP_Booklet_English-version-2022-Digital-version-1.pdf",
         locator="booklet, section 'What next?'; FAQ, question 1",
         quote="Building more and more multiple-regions of the mouse brain with the target of the whole mouse brain by 2024. [FAQ:] By around 2024, the Blue Brain Project aims to have reached a cellular-level model of an entire mouse brain. It will be a first draft at the cellular-level of detail. In other words, a digital model with all the neurons (around 100 million), most of the types of neurons (around 1,000 different types) in the morphological detail (with all their tree like branches) and most of the synapses that they form (around a trillion).",
         kind="forecast", scored="yes", deadline="2024-12-31", deadline_text="by 2024 / by around 2024",
         validation_stated="None stated for the first draft.",
         note="The FAQ (https://www.epfl.ch/research/domains/bluebrain/frequently_asked_questions/) is undated; the booklet gives the date. A project target made two years before the deadline. Scored on published reports: release of the reconstruction or a simulation of it, with the project's own nominal counts (at least 90% of about 100 million neurons; 'most' of about 1,000 neuron types in morphological detail, encoded as a detailed model; 'most' of about a trillion synapses, encoded as at least 501 billion, i.e. more than half). We found neither a release nor a simulation; the closing statement's 'reference' model, with simplified models for lesser-known areas, is not documented in a paper, preprint or data release we could find. The project ended in December 2024 calling its mission accomplished ('semi-automated algorithmic reconstruction of model mouse brains'), with 'detailed models for most parts of the mouse brain and simplified models for lesser known brain areas'; we found no paper, preprint or data release of such a whole-brain model or its simulation."),
    dict(id="M06a", author="Henry Markram", work="'The Blue Brain Project', Nature Reviews Neuroscience 7:153-160, February 2006 (doi:10.1038/nrn1848)",
         date_made="2006-02-01", source="https://doi.org/10.1038/nrn1848", locator="closing section, p. 159",
         quote="With current data and technology, a highly accurate Blue Column is possible within the next 2 years. Indeed, the first version of the Blue Column, which has 10,000 neurons, has already been built and simulated; it is the refinement of the detailed properties and calibration of the circuit that takes time.",
         kind="forecast", scored="yes", deadline="2008-02-01", deadline_text="within the next 2 years (from 1 February 2006, the paper's publication date)",
         validation_stated="'highly accurate': refined and calibrated against data",
         note="'Highly accurate' has no stated test; we score the project's own dated report of a calibrated column model (November 2007), and note that the peer-reviewed validation came in 2015. The same paragraph reports the first version as already built and simulated (row S01a)."),
    dict(id="M06b", author="Henry Markram", work="'The Blue Brain Project', Nature Reviews Neuroscience 7:153-160, February 2006",
         date_made="2006-02-01", source="https://doi.org/10.1038/nrn1848", locator="closing section, p. 159",
         quote="A point neuron model of the neocortex is already feasible, and a detailed cellular-level model is feasible within 5 years.",
         kind="forecast", scored="yes", deadline="2011-02-01", deadline_text="within 5 years (from 1 February 2006, the paper's publication date)",
         validation_stated="none",
         note="'Feasible' is a capability claim; we score whether such a model was reported. The species is not stated; the project's column was rat, so the main reading is the whole rat neocortex, the loose reading the whole neocortex of any species."),
    dict(id="M06c", author="Henry Markram", work="'The Blue Brain Project', Nature Reviews Neuroscience 7:153-160, February 2006",
         date_made="2006-02-01", source="https://doi.org/10.1038/nrn1848", locator="closing section, p. 159",
         quote="A model of the entire brain at the cellular level will probably take the next decade.",
         kind="forecast", scored="yes", deadline="2016-02-01", deadline_text="the next decade (from 1 February 2006, the paper's publication date)",
         validation_stated="none",
         note="Hedged ('probably'). Species not stated; the paragraph goes on to 'detailed models of mammalian brains, including that of man, in the near future', so we read it as any mammal's whole brain at cellular level."),
    dict(id="M06d", author="Henry Markram", work="'The Blue Brain Project', Nature Reviews Neuroscience 7:153-160, February 2006",
         date_made="2006-02-01", source="https://doi.org/10.1038/nrn1848", locator="closing section, p. 159",
         quote="A molecular-level model of a NCC is probably feasible within 5 years, and linking biochemical pathways to models of the genome will probably have been achieved within 10 years.",
         kind="unverifiable", scored="no", deadline="2011-02-01", deadline_text="within 5 years; within 10 years",
         validation_stated="",
         note="Not scored: 'molecular-level model' of a column and 'linking biochemical pathways to models of the genome' name no test we can apply to the published record."),
    dict(id="FENG21", author="Jianfeng Feng (Fudan University)", work="Report of the Shanghai municipal brain-science project results, 22 July 2021 (Sina Finance; also Shanghai science and technology party-building site)",
         date_made="2021-07-22", source="https://finance.sina.com.cn/tech/2021-07-22/doc-ikqcfnca8304122.shtml", locator="quotation of Feng Jianfeng, first paragraph",
         quote="2018年，我们搭建出了由7000万个脉冲神经元组成的‘冯脑’,随后它开始加速发育，现在已有200亿个神经元，年底前预计神经元可达千亿个。 [In 2018 we built the 'Feng brain' of 70 million spiking neurons; it then began to develop faster, now has 20 billion neurons, and by the end of the year is expected to reach 100 billion neurons.]",
         kind="forecast", scored="yes", deadline="2021-12-31", deadline_text="by the end of the year (2021)",
         validation_stated="resting-state similarity to his own brain reported for the 20-billion model (92%)",
         note="Main reading: the literal 100 billion neurons (90% rule: 90 billion), in his team's model. The reporter's next sentence says the template is his own brain, 'with 86 billion neurons'; the loose reading takes that count. Our translation."),
    # --- not scored ---
    dict(id="BBC09", author="BBC News (Jonathan Fildes), reporter's summary plus a direct quotation of Markram",
         work="'Artificial brain '10 years away'', BBC News, 22 July 2009",
         date_made="2009-07-22", source="http://news.bbc.co.uk/2/hi/8164060.stm", locator="first paragraph and first quotation",
         quote="A detailed, functional artificial human brain can be built within the next 10 years, a leading scientist has claimed. [...] \"It is not impossible to build a human brain and we can do it in 10 years,\" he said.",
         kind="paraphrase", scored="no", deadline="2019-07-22", deadline_text="within the next 10 years",
         validation_stated="",
         note="Not scored: the same forecast as M09. The first sentence is the reporter's summary, not Markram's words, but Wikipedia's 'Mind uploading' article puts it in quotation marks after 'Henry Markram, said' (revision 1389689900, 5 December 2026: https://en.wikipedia.org/w/index.php?title=Mind_uploading&oldid=1389689900). The quoted sentence differs from the TED transcript ('a human brain' against 'a brain')."),
    dict(id="TR07", author="Technology Review, reporting the Blue Brain team (no byline on the current web page)",
         work="'A Working Brain Model', Technology Review, 28 November 2007",
         date_made="2007-11-28", source="https://www.technologyreview.com/2007/11/28/35807/a-working-brain-model/", locator="first paragraph",
         quote="By demonstrating that their simulation is realistic, the researchers say, these results suggest that an entire mammal brain could be completely modeled within three years, and a human brain within the next decade.",
         kind="paraphrase", scored="no", deadline="2010-11-28", deadline_text="within three years (mammal brain); within the next decade (human brain, 2017)",
         validation_stated="",
         note="Not scored: a reporter's paraphrase without a direct quotation. Neither a whole mammal brain nor a human brain had been modelled at cellular level by either date, or by December 2026."),
    dict(id="HBP12", author="Human Brain Project consortium (Preparatory Study)",
         work="'The Human Brain Project: A Report to the European Commission', April 2012",
         date_made="2012-04",
         source="http://ec.europa.eu/research/participants/portal/doc/call/h2020/fetflag-1-2014/1595110-6pilots-hbp-publicreport_en.pdf",
         locator="Figure 22 (p. 40), 'A roadmap for the Brain Simulation Platform (BSP) - major landmarks'; text p. 41",
         quote="Capability to build & simulate cellular level models of rodent-scale whole brain [BSP2] [...] Capability to build & simulate multiscale models of the human brain [BSP4] [...] The HBP, by contrast, would build and simulate biologically realistic models of the complete human brain, at least at the cellular level",
         kind="variant", scored="no", deadline="2023-09-30", deadline_text="BSP2 about year 4-5 of 10; BSP4 at year 10 (project years from October 2013)",
         validation_stated="",
         note="Variant of HBPm and HBPh: the dates are read off a graphic (landmarks placed along a year axis), so we use the Commission's dated restatement (2020, 2024) for scoring. Same outcome for either set of dates."),
    dict(id="K05a", author="Ray Kurzweil", work="The Singularity Is Near (Viking, 2005), chapter 1 'The Six Epochs' (excerpt on the publisher's page)",
         date_made="2005-09", source="https://penguinrandomhousehighereducation.com/book?isbn=9780143037880", locator="chapter 1, list of the book's principal ideas",
         quote="We already have impressive models and simulations of a couple dozen of the brain's several hundred regions. Within two decades, we will have a detailed understanding of how all the regions of the human brain work.",
         kind="unverifiable", scored="no", deadline="2025-09-30", deadline_text="within two decades",
         validation_stated="",
         note="Not scored: 'detailed understanding' names no measurable test. His dated forecasts of models of all regions are for the late 2020s and are not yet due."),
    dict(id="K05b", author="Ray Kurzweil", work="The Singularity Is Near (Viking, 2005), chapter 1 'The Six Epochs' (excerpt on the publisher's page)",
         date_made="2005-09", source="https://penguinrandomhousehighereducation.com/book?isbn=9780143037880", locator="chapter 1, list of the book's principal ideas",
         quote="We will have effective software models of human intelligence by the mid-2020s.",
         kind="unverifiable", scored="no", deadline="", deadline_text="by the mid-2020s (no exact date; not scored)",
         validation_stated="",
         note="Not scored here: the outcome depends on reading. If any software that performs like a person counts, language models arguably meet it; if, as in his argument, the models come from reverse-engineering the brain, no such model exists. Hindsight (Envisioning) grades it 'partly true', Signal Net 'wrong mechanism'."),
]

TARGET_FIELDS = ["id", "reading", "species", "extent", "structure", "detail", "neurons_nominal", "neurons_min",
                 "synapses_nominal", "synapses_min", "rtf_max", "team", "needs_validation", "note"]
HUMAN_N, MOUSE_N, RAT_CTX_N = 86e9, 70e6, 55.2e6
F = 0.9     # a named count is met at 90% of it


def T(i, reading, species, extent, structure, detail, n, syn="", rtf="", note="", syn_min=None, team="", validation=""):
    return (i, reading, species, extent, structure, detail, n, F * n if n else 0, syn,
            (syn_min if syn_min is not None else (F * syn if syn != "" else "")), rtf, team, validation, note)


TARGETS = [
    T("BB05", "main", "rat", "microcircuit", "neocortex", "detailed", 1e4, note="one neocortical column, about 10,000 neurons"),
    T("BB05", "loose", "rat", "microcircuit", "neocortex", "any", 1e4, note="any built and simulated column model, level of detail not required"),
    T("M06a", "main", "rat", "microcircuit", "neocortex", "detailed", 1e4, validation="yes",
      note="calibrated column model: a report that the model was compared with experimental data (accuracy as claimed by the team)"),
    T("M06b", "main", "rat", "whole_cortex", "neocortex", "detailed", RAT_CTX_N, note="whole rat neocortex, cellular level"),
    T("M06b", "loose", "mammal", "whole_cortex", "neocortex", "detailed", 0, note="whole neocortex of any mammal, cellular level"),
    T("M06c", "main", "mammal", "whole_brain", "any", "detailed", 0, note="whole brain of any mammal, cellular level"),
    T("M09", "main", "human", "whole_brain", "any", "detailed", HUMAN_N, note="detailed model of the human brain"),
    T("M09", "loose", "human", "whole_brain", "any", "point", HUMAN_N, note="any neuron-by-neuron simulation of the whole human brain"),
    T("MOD09", "main", "any", "any", "any", "point", 2e10, 2e14, 10, note="human cortex scale, near real time (at most 10x slower)"),
    T("SA12", "main", "human", "whole_brain", "any", "detailed", HUMAN_N, note="first simulations of the human brain, cellular level"),
    T("SA12", "loose", "human", "whole_brain", "any", "point", HUMAN_N, note="any neuron-by-neuron simulation of the whole human brain"),
    T("DIE13", "main", "human", "whole_brain", "any", "point", HUMAN_N, 1.04e15, note="every neuron and his 100 x 10.4 trillion synapses"),
    T("DIE13", "loose", "human", "whole_brain", "any", "point", HUMAN_N, note="every neuron, synapse count not required"),
    T("HBPm", "main", "mouse", "whole_brain", "any", "detailed", MOUSE_N, note="whole mouse brain, cellular level"),
    T("HBPm", "loose", "mouse", "whole_brain", "any", "point", MOUSE_N, note="whole mouse brain, any neuron-by-neuron model"),
    T("HBPh", "main", "human", "whole_brain", "any", "detailed", HUMAN_N, note="whole human brain, cellular level"),
    T("HBPh", "loose", "human", "whole_brain", "any", "point", HUMAN_N, note="any neuron-by-neuron simulation of the whole human brain"),
    T("BBP22", "main", "mouse", "whole_brain", "any", "detailed", 1e8, 1e12, syn_min=5.01e11,
      note="whole mouse brain: the project's ~100 million neurons, 'most' of the ~1,000 types in morphological detail (not encoded; read as detailed), more than half of ~1 trillion synapses; release of the model or a simulation"),
    T("FENG21", "main", "human", "whole_brain", "any", "point", 1e11, team="Jianfeng Feng",
      note="his team's model (of his own brain) at the literal 100 billion neurons"),
    T("FENG21", "loose", "human", "whole_brain", "any", "point", HUMAN_N, team="Jianfeng Feng",
      note="his team's model at the human count of 86 billion neurons"),
]

SIM_FIELDS = ["id", "date", "date_note", "team", "species", "extent", "structure", "detail", "neurons", "synapses", "rtf",
              "validated", "validation", "status", "source", "note"]
SIMULATIONS = [
    dict(id="S00", date="2005-10-27", date_note="completion date on the author's web page", team="Eugene Izhikevich (The Neurosciences Institute)",
         species="generic", extent="network", structure="thalamocortical", detail="point", neurons=1e11, synapses=1e15, rtf=4.32e6,
         validated="no", validation="none reported beyond rhythms seen in the network", status="web page",
         source="https://www.izhikevich.org/human_brain_simulation/Blue_Brain.htm",
         note="'On October 27, 2005 I finished simulation of a model that has the size of the human brain. The model has 100,000,000,000 neurons [...] and almost 1,000,000,000,000,000 [...] synapses.' A generic thalamocortical sheet, not a model of a particular brain; 'One second of simulation took 50 days'. The synapse figure is an upper bound ('almost')."),
    dict(id="S01a", date="2006-02-01", date_note="journal issue (February 2006)", team="Blue Brain Project (Markram, Nature Reviews Neuroscience 7:153)",
         species="rat", extent="microcircuit", structure="neocortex", detail="unstated", neurons=1e4, synapses="", rtf="",
         validated="no", validation="none reported; calibration still under way", status="peer-reviewed",
         source="https://doi.org/10.1038/nrn1848",
         note="'the first version of the Blue Column, which has 10,000 neurons, has already been built and simulated; it is the refinement of the detailed properties and calibration of the circuit that takes time'. The neuron model of this first version is not stated; the project's timeline says its first column model of 2006 used 'a simplified neuron model', and its 2008 website that a cellular-level model was completed at the end of 2006. We therefore count it only for the loose reading of BB05."),
    dict(id="S02", date="2007-11-26", date_note="announcement of the end of phase I", team="Blue Brain Project (EPFL, IBM)",
         species="rat", extent="microcircuit", structure="neocortex", detail="detailed", neurons=1e4, synapses=3e7, rtf="",
         validated="yes", validation="team reports the model behaves like the biological column after comparison with experiments (not peer-reviewed)",
         status="announcement", source="https://bbp.epfl.ch/bbp/research/domains/bluebrain/index.html%3Fp=511.html",
         note="Timeline: 'November 26, marks the end of the first phase of the Project, which announces the completion of an initial model of the rat cortical column'; phase I delivered 'a new simulation and calibration process'. Size from Technology Review, 28 Nov 2007 (10,000 neurons, 30 million synapses). A conference abstract of 6 July 2007 (BMC Neuroscience 8(Suppl 2), Schürmann, Hill and Markram) already describes how 'the column is simulated and calibrated in an iterative process', without numbers or results; with that date BB05 is 30 days late instead of five months."),
    dict(id="S03", date="2008-01-01", date_note="journal issue (run in October 2006)", team="KTH Stockholm and IBM (Djurfeldt, Lansner et al., IBM J. Res. Dev. 52:31)",
         species="generic", extent="network", structure="neocortex", detail="reduced", neurons=2.2e7, synapses=1.1e10, rtf=5942,
         validated="no", validation="attractor dynamics as in smaller versions of the model", status="peer-reviewed",
         source="https://doi.org/10.1147/rd.521.0031",
         note="Model of layers II/III of a 16 cm^2 cortical patch with Hodgkin-Huxley-type neurons of a few compartments ('biophysical model neurons'), not reconstructed morphologies; 500 synapses per neuron. 1 s of activity took 5,942 s (Lansner, 2011 talk)."),
    dict(id="S04", date="2009-11-18", date_note="SC09 conference paper and IBM announcement", team="IBM Almaden and LBNL (Ananthanarayanan, Esser, Simon, Modha)",
         species="generic", extent="network", structure="thalamocortical", detail="point", neurons=1.617e9, synapses=8.87e12, rtf="",
         validated="no", validation="none (network statistics)", status="peer-reviewed",
         source="https://doi.org/10.1145/1654059.1654124",
         note="'The Cat is Out of the Bag: Cortical Simulations with 10^9 Neurons, 10^13 Synapses', SC09. Single-compartment neurons; 'roughly 643 times slower than real-time per Hertz of average neuronal firing rate' (mean rate 19.1 Hz in that run)."),
    dict(id="S05a", date="2011-09-19", date_note="journal publication", team="IBM Research (Kozloski and Wagner, Frontiers in Neuroinformatics 5:15)",
         species="generic", extent="network", structure="neocortex", detail="detailed", neurons=1.024e6, synapses=1e10, rtf="",
         validated="no", validation="none (scaling study; action potentials shown)", status="peer-reviewed",
         source="https://doi.org/10.3389/fninf.2011.00015",
         note="'An ultrascalable solution to large-scale neural tissue simulation': up to 1,024,000 neurons built from 20 reconstructed rat neocortical morphologies (about 1,100 compartments each), with '10 billion conductance-based synapses and gap junctions', simulated on Blue Gene/P. A tissue simulation, not a model of a particular column or brain."),
    dict(id="S05", date="2012-11-14", date_note="IBM blog and research report RJ10502", team="IBM Research and LBNL (Compass simulator on Sequoia; Wong, Preissl, Modha et al.)",
         species="generic", extent="network", structure="network", detail="point", neurons=5.3e11, synapses=1.37e14, rtf=1542,
         validated="no", validation="none (scaling benchmark of TrueNorth cores wired after macaque long-range pathways)", status="announcement",
         source="https://modha.org/2012/11/1014-2",
         note="'2.084 billion neurosynaptic cores containing 53x10^10 neurons and 1.37x10^14 synapses running only 1542x slower than real time'."),
    dict(id="S06", date="2013-08-02", date_note="press release", team="RIKEN, OIST, Forschungszentrum Jülich (NEST on the K computer)",
         species="generic", extent="network", structure="network", detail="point", neurons=1.73e9, synapses=1.04e13, rtf=2400,
         validated="no", validation="none (benchmark of the simulator)", status="announcement",
         source="https://www.riken.jp/en/news_pubs/research_news/pr/2013/20130802_1/",
         note="40 minutes for 1 second of network activity (factor 2,400). Random network, not a brain model."),
    dict(id="S07", date="2015-10-08", date_note="journal publication", team="Blue Brain Project (Markram et al., Cell 163:456)",
         species="rat", extent="microcircuit", structure="neocortex", detail="detailed", neurons=31000, synapses=3.7e7, rtf="",
         validated="yes", validation="'Simulations reproduce an array of in vitro and in vivo experiments without parameter tuning'", status="peer-reviewed",
         source="https://doi.org/10.1016/j.cell.2015.09.029",
         note="A later, larger reconstruction (0.29 mm^3 of juvenile rat somatosensory cortex, ~31,000 neurons, ~37 million synapses), not a review of the 2007 model."),
    dict(id="S07b", date="2022-05-06", date_note="talk at the CAS National Center for Mathematics and Interdisciplinary Sciences (account dated 7 May 2022)", team="Fudan University (Jianfeng Feng's team, 'digital twin brain')",
         species="human", extent="whole_brain", structure="whole_brain", detail="point", neurons=86e9, synapses="", rtf=508,
         validated="yes", validation="correlation 0.87 between model and biological brain activity", status="announcement",
         source="http://www.ncmis.cas.cn/xwdt/zhxw/202205/t20220507_7557904.html",
         note="'2022年5月6日上午，复旦大学冯建峰教授 [...] 在减速比1：508的条件下，在10,000张GPU卡上实现了八百六十亿的数字孪生脑（DTB）的模拟，DTB和生物脑活动之间的相关系数为0.87。' (On 6 May 2022 Feng reported a simulation of the 86-billion[-neuron] digital twin brain on 10,000 GPUs at a slowdown of 1:508, with correlation 0.87 to biological brain activity; our translation.) Talk abstract: http://www.amss.cas.cn/mzxsbg/202204/t20220429_6441873.html. Synapse count not stated."),
    dict(id="S08", date="2022-11-29", date_note="arXiv v1", team="Fudan University and others (Lu, ..., Jianfeng Feng et al., 'digital twin brain')",
         species="human", extent="whole_brain", structure="whole_brain", detail="point", neurons=86e9, synapses=1e13, rtf=60,
         validated="yes", validation="tracks resting-state BOLD of the person modelled (correlation 0.9 in v1; not stated at which model size)", status="preprint",
         source="https://arxiv.org/abs/2211.15963v1",
         note="v1: 'a spiking neural network model composed of up to 86 billion interacting neurons and 10 trillion synapses'; 10,000 GPUs; 'a time-to-solution of 60 with average firing rate 17.5 HZ'. The team first reported the 86-billion-neuron model in a talk on 6 May 2022 (row S07b)."),
    dict(id="S09", date="2023-05-23", date_note="bioRxiv posting (model data on Zenodo from 12 May)", team="Blue Brain Project (Isbister, Ecker, Pokorny, Reimann et al.)",
         species="rat", extent="region", structure="neocortex", detail="detailed", neurons=4.2e6, synapses=1.32e10, rtf="",
         validated="yes", validation="reproduces layer-specific responses and several laboratory experiments in silico", status="preprint",
         source="https://doi.org/10.1101/2023.05.17.541168",
         note="Eight subregions of the non-barrel primary somatosensory cortex of juvenile rat; later published in eLife."),
    dict(id="S10", date="2023-08-02", date_note="arXiv:2308.01241 v1 (journal publication 19 December 2024)", team="Lu, ..., Jianfeng Feng et al. (Fudan; arXiv:2308.01241, then Nature Computational Science 4:890)",
         species="human", extent="whole_brain", structure="whole_brain", detail="point", neurons=86e9, synapses=4.78e13, rtf=65,
         validated="yes", validation="reproduces resting-state BOLD signals (data assimilation started at 200 million neurons, then sampled up); interacts with a visual task", status="preprint",
         source="https://arxiv.org/abs/2308.01241",
         note="Journal version: Nature Computational Science 4:890-898 (2024), doi:10.1038/s43588-024-00731-3. 14,012 GPUs; 1 s of biological time took 65 s at ~7 Hz mean firing (78.8 s at 15 Hz, 118.8 s at 30 Hz). Leaky integrate-and-fire neurons placed in MRI voxels."),
    dict(id="S11", date="2025-08-15", date_note="RIKEN list of accepted SC25 papers (Allen Institute release 17 Nov 2025)", team="University of Electro-Communications, Allen Institute, RIKEN and others (Kuriyama et al.)",
         species="mouse", extent="whole_cortex", structure="neocortex", detail="detailed", neurons=9e6, synapses=2.6e10, rtf=32,
         validated="yes", validation="resting-state activity; the release says it reproduces experimental recordings", status="announcement",
         source="https://www.r-ccs.riken.jp/en/outreach/topics/20250815-1/",
         note="'Microscopic-Level Mouse Whole Cortex Simulation Composed of 9 Million Biophysical Neurons and 26 Billion Synapses on the Supercomputer Fugaku' (SC25, doi:10.1145/3712285.3759819). Whole cortex, not whole brain (about 70 million neurons). '32 times slower than real time' (Arkhipov, GeekWire, 17 Nov 2025). Registry SS-0023."),
    dict(id="S11b", date="2025-09-20", date_note="submission date in OpenReview's record, read in a third party's copy of it (not the day it became public: the file we read is dated 25 September 2025, its reviews 16 to 31 October 2025, and the earliest copy we hold of a listing showing it readable by everyone is from 19 May 2026)", team="anonymous authors ('MouseDTB', ICLR 2026 submission 25506; built on the Digital Brain platform of Lu et al. 2024)",
         species="mouse", extent="whole_brain", structure="whole_brain", detail="point", neurons=71e6, synapses=1.02e12, rtf=12.96,
         validated="yes", validation="compared with fMRI (BOLD) recordings of mice, driven by input currents fitted to the same recordings in chosen regions: correlation 0.901 with one resting-state recording, 0.554 on average over nine task sessions; decoded behaviour 67.33% over the sequence, 55.56% at odour onset", status="preprint",
         source="https://openreview.net/forum?id=uajSG0jubM",
         note="A conference manuscript under double-blind review: the record shows five reviews dated October 2025; a May 2026 copy of an OpenReview profile page lists it as 'Submitted to ICLR 2026'; we found no decision, so it is not an accepted or published paper as far as we can tell. 'Simulations of the full-scale mouse DTB with approximately 71 million neurons and 1.02 trillion synapses are performed on a GPU-based high-performance computing (HPC) system comprising 160 nodes and 640 GPUs' (section 3.2); Table 2: at full synaptic degree, mean firing 4.251 Hz, real-time factor 12.96. Leaky integrate-and-fire neurons placed in 580 regions; wiring inferred from tracer data and a cell atlas, not measured neuron by neuron. Parameters were fitted on a version with 1/80 of the synapses per neuron and scaled up. Entered on 8 December 2026 under q072/RULE.md (passages in q072/excerpts.csv); it counts only for the loose reading of HBPm."),
    dict(id="S12", date="2026-09-23", date_note="arXiv v1", team="Guangnan Feng et al. (CerebroSim, LineShine supercomputer, Shenzhen)",
         species="human", extent="whole_brain", structure="whole_brain", detail="point", neurons=86e9, synapses=1e14, rtf="",
         validated="no", validation="designed to reproduce resting-state dynamics (normal and epileptic)", status="preprint",
         source="https://arxiv.org/abs/2609.27482",
         note="Leaky integrate-and-fire neurons, MRI-derived; 18,432 nodes; speed relative to real time not reported."),
]

REF_FIELDS = ["quantity", "value", "source", "note"]
REFERENCE = [
    ("human_brain_neurons", HUMAN_N, "https://doi.org/10.1002/cne.21974", "Azevedo et al. 2009: 86.1 +/- 8.1 billion neurons in four adult male brains"),
    ("mouse_brain_neurons", MOUSE_N, "https://medicine.yale.edu/news-article/need-for-speed-yale-researcher-uses-technology-to-scale-brain-mapping", "about 70 million (as on our /milestones/ page)"),
    ("human_cortex_neurons_modha2009", 2e10, "https://doi.org/10.1145/1654059.1654124", "Ananthanarayanan et al. 2009, Table 1 (human: 200 x 10^8 neurons)"),
    ("human_cortex_synapses_modha2009", 2e14, "https://doi.org/10.1145/1654059.1654124", "Ananthanarayanan et al. 2009, Table 1 (human: 200 x 10^12 synapses)"),
    ("human_brain_synapses_diesmann2013", 1.04e15, "https://www.riken.jp/en/news_pubs/research_news/pr/2013/20130802_1/", "10.4 trillion synapses called 1% of the human brain's network, x 100"),
    ("first_exaflop_machine", 1.102e18, "https://top500.org/lists/top500/list/2022/06/", "Frontier, TOP500 June 2022, Rmax 1.102 EFlop/s (first list with an exaflop machine)"),
    ("rat_cortex_neurons", RAT_CTX_N, "https://doi.org/10.1145/1654059.1654124", "Ananthanarayanan et al. 2009, endnote 1: the rat cortex has 55.2 x 10^6 neurons"),
    ("top_machine_2019", 1.486e17, "https://top500.org/lists/top500/list/2019/11/", "Summit, TOP500 November 2019, Rmax 148.6 PFlop/s"),
]


def write(name: str, fields: list[str], rows: list[dict]) -> None:
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def g(x) -> str:
    return "" if x == "" else f"{float(x):.6g}"


def main() -> None:
    write("predictions.csv", PRED_FIELDS, PREDICTIONS)
    write("targets.csv", TARGET_FIELDS, [dict(zip(TARGET_FIELDS, (t[0], t[1], t[2], t[3], t[4], t[5], g(t[6]), g(t[7]),
                                                                  g(t[8]), g(t[9]), g(t[10]), t[11], t[12], t[13]))) for t in TARGETS])
    write("simulations.csv", SIM_FIELDS, [{**s, "neurons": g(s["neurons"]), "synapses": g(s["synapses"]), "rtf": g(s["rtf"])}
                                          for s in SIMULATIONS])
    write("reference.csv", REF_FIELDS, [dict(zip(REF_FIELDS, (q, g(v), src, n))) for q, v, src, n in REFERENCE])


if __name__ == "__main__":
    main()
