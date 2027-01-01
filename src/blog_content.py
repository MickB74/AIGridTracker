"""
Blog content — curated stories and project narrative for the GridWatch AI blog tab.
Each story is a dict with: id, section, title, date, author, summary, body (markdown),
and optional tags. Sections: "stories" for reported pieces, "about" for project mission.

`art` names the generated hero illustration (see `src/blog_art.py` for the theme
keys). It's optional — `blog_art.theme_for()` guesses from the id/title/tags when
it's missing — but set it explicitly: the keyword guess reads the whole tag list
and picks up the wrong subject often enough not to be trusted.
"""

import datetime as _dt

# ──────────────────────────────────────────────────────────────────────────────
# PROJECT / "ABOUT US" SECTION
# ──────────────────────────────────────────────────────────────────────────────

ABOUT_SECTION = {
    "title": "About AI GridWatch",
    "tagline": "News and sourced data on AI data centers, the grid, and the places they are built.",
    "body": """\
**AI GridWatch** covers the build-out of AI data centers in the United States:
where campuses are proposed, what local and state governments decide about them,
and what they mean for electricity, water and bills.

What we publish:

- **Daily news and analysis.** [Top stories](/news/) ranks the day's reporting by
  outlet quality, the [blog](/blog/) carries our own reporting and weekly reviews,
  and the [story tracker](/story-tracker.html) archives local coverage by place.
  Automated groupings are labelled as such.
- **Every claim carries its date and its document.** The
  [moratorium tracker](/moratoriums.html) records where local and state governments
  have paused or banned data centers, and each row carries the ordinance or council
  record behind it plus the date we last read it. A row we could not source is
  labelled unverified, and a moratorium that has lapsed says so.
- **The paper trail, not the press release.** The
  [project tracker](/projects.html) points at where a campus's public record actually
  lives — state environmental permits, county filings, the interconnection queue, the
  PUC docket — and distinguishes a public register from a search query, because those
  are different claims.
- **Open coefficients, cited sources.** Every number on the
  [impact calculator](/impact.html) links to the primary disclosure or peer-reviewed
  study it came from — IEA, Google, Epoch AI, ML.ENERGY, EPRI, EIA, PJM. Where a
  figure is an estimate we say so.
- **Officials on the record.** The [officials directory](/officials.html) and the
  [scorecard](/scorecard.html) list documented data-center positions for senators,
  representatives and governors where they exist, and *no record found* where they
  do not.

Everything here is a static page built from committed data. There are no accounts
and no trackers beyond a privacy-preserving page counter.

This project is independent, unfunded, and open-source. It is not affiliated with any
cloud provider, data-center developer, or advocacy group.

*— The GridWatch AI team*
""",
}

# ──────────────────────────────────────────────────────────────────────────────
# BLOG STORIES
# ──────────────────────────────────────────────────────────────────────────────

BLOG_STORIES = [
    {
        "id": "wisconsin-data-center-nda-lawsuit-16-agreements-wedc-2027",
        "art": "oversight",
        "section": "stories",
        "title": (
            "A Wisconsin Lawsuit Puts 16 Data Center Secrecy Agreements in "
            "Front of a Judge. It Does Not Ask to Stop a Single Project."
        ),
        "seo_title": "Wisconsin Data Center NDA Lawsuit: 16 Secrecy Deals Named",
        "date": _dt.date(2027, 1, 1),
        "author": "GridWatch AI",
        "tags": ["Wisconsin", "NDAs", "Public Records", "Open Meetings",
                 "WEDC", "Meta", "Port Washington", "Janesville",
                 "Beaver Dam", "Menomonie"],
        "summary": (
            "Two resident organizations and three individuals have sued "
            "Wisconsin's economic development agency, six local governments "
            "and ten developers in Dane County, asking a judge to void the "
            "secrecy terms in 16 data center agreements. Everything in the "
            "complaint is an allegation and no defendant has answered in "
            "court. Here is what the agreements are said to contain, what "
            "the suit asks for, and what it leaves alone."
        ),
        "body": """
A complaint dated December 28, 2026 asks a Dane County judge to declare that the secrecy terms in 16 Wisconsin data center agreements are void. The plaintiffs are Great Lakes Neighbors, Inc., which has chapters in Port Washington and Rock County, the Janesville group SNOW Janesville, and three residents of Dunn and Dodge counties. They are represented by the Public Integrity Project, a law firm based in Washington, D.C.

The [48-page complaint](https://publicintegrityproject.org/s/datacentercomplaint) is the source for nearly everything below. It is one side's account. No defendant has filed an answer, no judge has ruled on anything, and the copy the firm published has a blank where the case number and judge would go. [TMJ4's report](https://www.tmj4.com/news/local-news/county-reporting/ozaukee-county/ozaukee-county-neighbors-react-to-latest-open-records-lawsuit-over-wisconsin-data-centers-filed-by-national-firm) links the Dane County docket under case number 2026CV004178.

## Who is being sued

The public defendants are the Wisconsin Economic Development Corporation (WEDC), Rock County, the Town of Beloit, the cities of Janesville, Beaver Dam, Menomonie and Port Washington, and the Beaver Dam Area Development Corporation.

The [complaint](https://publicintegrityproject.org/s/datacentercomplaint) also names ten developers: Meta Platforms, three limited liability companies it alleges are Meta fronts (Balloonist, Cambrin and Degas), Vantage Data Centers, Oracle America, Mortenson Development, Provident Realty, Viridian Acquisitions, and one company the plaintiffs could not identify, listed as "Unknown Developer A." The complaint says the developers are joined because Wisconsin's declaratory judgment statute requires naming anyone whose interests a ruling would affect.

## The 16 agreements

The agreements are attached to the complaint as Exhibits A through P. Fourteen are nondisclosure agreements. Two are development agreements with confidentiality clauses.

| Public body | Counterparty | When signed, per the complaint |
|---|---|---|
| WEDC | Balloonist | August 2023 |
| Rock County | Balloonist | Days after the WEDC agreement |
| Beaver Dam Area Development Corp. | Balloonist | December 2023 |
| City of Menomonie | Balloonist | February 2024 |
| Rock County | Cambrin | Early 2025 |
| Town of Beloit | Cambrin | February 6, 2025 |
| Rock County | Mortenson | Late February 2025 |
| Town of Beloit | Mortenson | Around the same time |
| WEDC | Vantage | July 14, 2025 |
| WEDC | Oracle | July 15, 2025 |
| Rock County | Unknown Developer A | October 2025 |
| Town of Beloit | Unknown Developer A | October 2025 |
| City of Janesville | Viridian and Provident (two agreements) | Autumn 2025 |
| City of Beaver Dam | Degas (development agreement) | Approved December 2, 2024 |
| City of Port Washington | Vantage (development agreement) | Approved August 19, 2025 |

The plaintiffs challenge two kinds of clause.

**Clauses that make the project's existence confidential.** The complaint says 12 of the 16 agreements do this, either in so many words or in effect. It quotes the Rock County agreement with Balloonist as covering "the existence of the project" and "the entity/company behind the project," and as barring the county from "confirming or commenting on any information." The plaintiffs' argument is that no exception in the public records law lets an official withhold the bare fact that a data center is proposed, and that a meeting notice that leaves that fact out cannot meet the open meetings law's requirement that a notice state the subject matter ["in such form as is reasonably likely to apprise members of the public"](https://docs.legis.wisconsin.gov/statutes/statutes/19/v/84/2).

**Clauses that route records requests through the developer.** The complaint says all 16 agreements require the public body to tell the developer when someone files a records request. Twelve give the developer a window to object. WEDC's standard form, as the complaint describes it, holds disclosure for five business days, then five more if WEDC rejects the developer's objection. Four agreements, all with Balloonist or Cambrin, are described as allowing disclosure only by court order. The plaintiffs set that against two statutes: the requirement to answer a request ["as soon as practicable and without delay"](https://docs.legis.wisconsin.gov/statutes/statutes/19/ii/35/4/a), and the provision that, outside a short list of exceptions, ["no authority is required to notify a record subject"](https://docs.legis.wisconsin.gov/statutes/statutes/19/ii/356/1) before release and no one is entitled to court review of a decision to release.

## The claim against the state agency

The first count is aimed at WEDC alone. State law says WEDC's records are open except, among other things, those on pending projects ["that, in the opinion of the corporation, must remain confidential to protect the competitive nature"](https://docs.legis.wisconsin.gov/statutes/statutes/238/i/08) of the project. The complaint argues that this lets WEDC decide, record by record, what stays confidential, and that its standard nondisclosure form instead lets the developer make the designation. The plaintiffs ask the court to declare WEDC's agreements with Vantage, Oracle and Balloonist void.

WEDC has not responded in court. The Center Square [reported](https://www.newslinelocal.com/2026/12/29/wedc-wisconsin-data-center-developers-face-lawsuit-over-ndas/) that the agency did not immediately answer a request for comment. In October, before the suit, WEDC told [Wisconsin Watch](https://wisconsinwatch.org/2026/10/wisconsin-data-centers-ndas-nondisclosure-agreements-wider-than-previously-known-wedc-economic-development/) that its nondisclosure agreements are "consistent with applicable public records laws" and are "one tool used to facilitate the exchange of business information" while companies weigh investments.

## What the complaint says happened

These are allegations. None has been tested.

- **Janesville.** SNOW Janesville asked on September 9, 2025 for the proposals the city received for the former GM site. The [complaint](https://publicintegrityproject.org/s/datacentercomplaint) says the city signed nondisclosure agreements with the two bidders several weeks later, then denied the request in full, citing "a legally binding Non-Disclosure Agreement." It says the group got the proposals in November, after the council had discussed them in closed session and after the Rock County district attorney threatened a mandamus action.
- **Menomonie.** The complaint says the city administrator forwarded records requests to the attorney for Balloonist and asked whether his client opposed release, which delayed disclosure by weeks. It quotes an October 2025 denial: "I am bound by a non-disclosure agreement with Balloonist."
- **Beaver Dam.** The complaint says a December 2024 closed session was noticed as a "Water and Wastewater Agreement" with "Degas LLC," with no mention of Meta or a data center, and that an October 2024 tax district packet referred only to "a developer."
- **Rock County and Beloit.** The complaint says the county's development manager told Cambrin in April 2025 that a letter of intent could "be handled administratively vs. formal action by the Town Bd. in a public meeting."
- **Meta.** The complaint's basis for calling the three LLCs Meta fronts is that Degas lists 1 Meta Way in Menlo Park as its principal office in its Wisconsin registration, and that the three share an officer and a lawyer. Ownership of Balloonist and Cambrin is pleaded "on information and belief," which means the plaintiffs are asserting it without claiming direct proof.

## Port Washington says it signed no NDA, and the complaint does not say it did

Port Washington Mayor Ted Neitzke IV told [FOX6](https://www.fox6now.com/news/wisconsin-data-center-lawsuit-challenges-non-disclosure-agreements) that "no Port Washington official has signed a non-disclosure agreement related to the data center project" and that the lawsuit "fails to allege that we did."

On that narrow point the complaint agrees with him. What it challenges in Port Washington is different: the two WEDC agreements with Vantage and Oracle, and a confidentiality clause in the city's own development agreement with Vantage. As quoted in the complaint, that clause requires the city to give Vantage "reasonable advance written notice" before a required disclosure and to "cooperate" if Vantage goes to court to block it. Whether a clause like that is lawful is the question the suit puts to the judge.

Separately, an Ozaukee County judge ruled in November that Port Washington broke the public records law in handling a resident's request about the same project, awarding $100 in damages, $1,000 in punitive damages and attorney's fees, [FOX6 reported](https://www.fox6now.com/news/port-washington-data-center-city-broke-open-records-law-judge-rules). FOX6's account of that ruling describes months of delay in producing records. It does not mention a nondisclosure agreement.

## What the suit does not ask for

The relief section asks for declarations that the clauses are void, an order barring the public defendants from relying on them or signing new ones with the same terms for a data center, and an order barring the developers from enforcing them. It asks for costs.

It does not ask the court to halt construction in Beaver Dam or Port Washington, to undo any approval, to award damages, or to order the release of any specific record. It does not ask to void the two development agreements as a whole, only their notice clauses. A win for the plaintiffs would change how officials handle future requests and meeting notices. It would not, by itself, reopen a decision already made.

## What happens next

The summons gives each defendant 20 days after being served to answer, and WEDC 45 days. No response from any defendant had been reported in court as of January 1.

In the Legislature, Rep. Clint Moses of Menomonie told [Wisconsin Watch](https://wisconsinwatch.org/2026/10/wisconsin-data-centers-ndas-nondisclosure-agreements-wider-than-previously-known-wedc-economic-development/) in October that he plans to reintroduce a bill banning data center nondisclosure agreements in January and to add WEDC to it. His earlier bill covered only local governments and received no hearing.

## If you are filing records requests now

Four things in these documents are usable anywhere in Wisconsin, whatever the court decides:

- **Ask for the agreement itself.** SNOW Janesville requested the nondisclosure agreements after its first request was denied, and received them, with the developers' names redacted.
- **Ask the state agency, and name the company.** Wisconsin Watch [reported](https://wisconsinwatch.org/2026/10/wisconsin-data-centers-ndas-nondisclosure-agreements-wider-than-previously-known-wedc-economic-development/) that a general request to WEDC for its data center agreements did not turn up all of them, and that a second request listing specific companies produced two more.
- **Read closed-session notices for unfamiliar LLC names**, then look up the LLC's state registration. The principal office address is what tied Degas to Meta in this complaint.
- **Read the development agreement's confidentiality section.** A city can truthfully say it signed no NDA and still have agreed to notify the developer of your request.

**See also:** the [Wisconsin state page](/states/wisconsin.html), the [Port Washington](/communities/port-washington-wi.html) and [Janesville](/communities/janesville-wi.html) community pages, the [OpenAI Stargate Wisconsin](/projects/openai-stargate-wisconsin.html) and [Meta Beaver Dam](/projects/meta-beaver-dam-wi.html) project dossiers, and the [moratorium tracker](/moratoriums.html).
""",
    },
    {
        "id": "de-soto-kansas-data-center-petition-rejected-resolution-2112-2026",
        "art": "oversight",
        "section": "stories",
        "title": (
            "De Soto's Data Center Petition Cleared the Signature Count by 11. "
            "The City Threw It Out Over a Missouri Notary, a Missing Sentence "
            "and Two Projects It Had Already Approved."
        ),
        "seo_title": "De Soto, Kansas Data Center Ban Petition Ruled Invalid",
        "date": _dt.date(2026, 12, 30),
        "author": "GridWatch AI",
        "tags": ["Kansas", "De Soto", "Citizen Petition", "Digital Realty",
                 "Beale Infrastructure", "Edgerton", "El Dorado"],
        "summary": (
            "On December 29 the De Soto, Kansas City Council declared a "
            "citizen petition to ban large data centers invalid instead of "
            "adopting it or sending it to voters. The city's "
            "resolution gives three separate reasons, and each one is a "
            "lesson for the next Kansas town that tries the same route. No "
            "court has reviewed any of them yet."
        ),
        "body": """
On Tuesday, December 29, the De Soto, Kansas City Council held a special meeting with one item on the [agenda](https://www.desotoks.us/AgendaCenter/ViewFile/Agenda/_12292026-699): a citizen petition asking the city to ban "high impact" data centers or put the ban to a public vote. The council did neither. It [declared the petition invalid](https://www2.ljworld.com/news/general-news/2026/dec/29/de-soto-city-council-declare-citizen-led-petition-to-ban-data-centers-invalid/), by adopting a resolution the city attorney had drafted.

Residents in Edgerton, El Dorado and Emporia used the same state initiative statute against data centers earlier this year. In all three, the question of whether the petition could go forward went to a judge. In De Soto, so far, only the city has answered it. This post walks through what the city's own documents say, because the reasons it gave are the ones every later petition in Kansas will be tested against.

## What the petition asked for

Kansas law, [K.S.A. 12-3013](https://www.ksrevisor.gov/statutes/chapters/ch12/012_030_0013.html), lets city voters propose an ordinance by petition. If enough qualified electors sign, the governing body must either pass the ordinance "without alteration" within 20 days of the clerk's certificate or call an election on it. An ordinance adopted this way cannot be repealed or amended by the council for 10 years. The statute does not apply to "administrative ordinances" or to ordinances subject to an election under another statute.

The De Soto petition, reproduced in the [city's meeting packet](https://drive.google.com/file/d/1hNwPS389ly3EolwqZ1JZGG8DO54ZlWiZ/view), would prohibit installing or operating any data center campus expected to draw 10 megawatts or more, anywhere in the city, including land annexed later. It defines "install and operate" to include "expanding, or modifying."

The timing matters. According to the [resolution](https://drive.google.com/file/d/1LYeUmbAONWh3A1g9f_pn-NboQdrw9bRa/view), the petition was filed with the city clerk on December 3, 2026. That is the same day the council [voted 5-0](https://johnsoncountypost.com/2026/12/10/digital-realty-data-center-de-soto-303639/) to approve a 20-year tax increment financing deal for Digital Realty's campus at Astra Enterprise Park, a project the Johnson County Post reports at $7.5 billion. By then the planning commission had approved Digital Realty's Phase 1 site plan on September 22 and Phase 2 on November 24, and a second developer, Beale Infrastructure, had site plan approval from April 2026 and was already building, the resolution says.

## Reason one: 15 signatures and a notary from across the state line

The petition needed 620 valid signatures. The Johnson County Election Office first reported 627 accepted out of 731 on December 14. After the city attorney questioned the count, the office issued an amended determination on December 22: 631 accepted out of 728. That is a cushion of 11.

The city attorney, Patrick Reavey, wrote in his [memo to the council](https://drive.google.com/file/d/1hNwPS389ly3EolwqZ1JZGG8DO54ZlWiZ/view) that 15 of the accepted signatures sit on two petition pages whose circulator affidavits were sworn in Kansas before a notary commissioned in Jackson County, Missouri. His position is that a Missouri notary cannot administer an oath in Kansas, so those two pages were never verified and their 15 signatures do not count. Remove them and the petition has 616, four short.

The Election Office did not endorse or reject that argument. Its [December 22 letter](https://drive.google.com/file/d/1vNB5JITZnarckPQ4XMXY6PVwrYWUasnG/view) says the commissioner's role "is limited to the verification of signatures" and that it is the city's responsibility to determine the petition's legal sufficiency.

## Reason two: the sheets people signed were not the form the county reviewed

This one would sink the petition even if every signature counted, on the city's reading.

Kansas petition law requires a specific first-person statement above the signature lines: that the signer personally signed, is a registered elector of the state and the city, and has written a correct address. Before circulating, the organizers sent their form to the Johnson County counselor, as the law requires. The counselor's [September 1 advisory opinion](https://drive.google.com/file/d/1JFYbxenJUAB3FnVrcj44q1Fu6LcdNnGo/view) noted that the form appeared to include "the recital required for all petition signers."

The resolution says the sheets actually circulated were a different layout, with ten signature rows instead of eight, and that the recital had been replaced by a repeat of the petition's opening sentence. It counts 79 signature sheets in the 189-page filing and says the recital appears on none of them. Local TV coverage described this as [six missing words](https://www.kmbc.com/article/de-soto-city-council-rejects-data-center-ban-petition/74814420); the resolution describes the whole recital as absent.

Note what the county opinion did and did not cover. It says in plain terms that it is limited to the legality of the form of the question, and that it does not address whether the ordinance is legislative or administrative.

## Reason three: the city says the ban is administrative, because the projects are already approved

This is the argument that reaches beyond De Soto. Under Kansas case law, voters can initiate legislative ordinances, meaning new general policy, but not administrative ones that carry out or undo decisions already made.

Two district courts have looked at nearly the same petition language this year and called it legislative. In El Dorado, a Butler County judge ruled in August that the ban could go to voters, as [Newsweek reported](https://www.newsweek.com/americans-fighting-data-centers-face-lawsuits-from-local-communities-12387964); De Soto's resolution acknowledges that El Dorado voters approved it on November 3 and that the city did not appeal. In Edgerton, the resolution says a Johnson County judge ruled the same way on November 3 and ordered the city to pass the ordinance or hold a vote. Edgerton [has appealed](https://edgertonks.org/why-the-city-is-appealing-the-recent-court-decision/) and says the appeal does not stop its March election.

De Soto's resolution argues its facts are different. Neither El Dorado nor Edgerton had an approved project with vested rights when its petition was filed, it says. De Soto has two, plus roughly 1,100 additional acres that Digital Realty has bought on land already zoned for the use. Because the petition's ban covers "operating," "expanding" and "modifying" with no grandfather clause, the city reads it as cancelling approvals already granted. And because the statute says "without alteration," the council could not adopt a version limited to future projects. The memo warns of litigation in which "alleged damages could be in the billions of dollars," and both De Soto and Edgerton point to a federal suit a developer filed against Trenton, Ohio after voters there banned a data center that was already under construction.

The resolution also makes a broader claim: that any citywide ban on a land use is zoning, and zoning in Kansas has to go through the planning commission, notice and hearing process, not an initiative. Edgerton's own statement says the Johnson County court did not address that question. No Kansas appellate court has.

## What this does and does not settle

The resolution is the city's legal opinion, adopted by the body the petition was addressed to. Residents at the meeting [asked](https://www2.ljworld.com/news/general-news/2026/dec/29/de-soto-city-council-declare-citizen-led-petition-to-ban-data-centers-invalid/) why the council was relying only on its own attorney and not a judge; Reavey answered that he was confident a judge would agree. One resident [told KSHB](https://www.kshb.com/news/local-news/kansas/johnson-county/city-of-de-soto-rejects-citizen-backed-petition-that-sought-to-block-data-center-development) the group plans to "look at every alternative that is available." The resolution anticipates that: it authorizes city officers to defend the decision against "declaratory, injunctive, mandamus, or other judicial relief." As of this writing we have found no court filing. The coverage we read does not report the council's vote tally, so we are not stating one.

For residents elsewhere in Kansas weighing the same route, the documents point to five practical things:

- **Circulate the exact form the county counselor reviewed.** Changing the layout afterward is how the required recital went missing.
- **Use a Kansas notary for every circulator affidavit.** Two pages cost this petition its margin, on the city's count.
- **Collect well past the threshold.** Eleven spare signatures was not enough room for a challenge to a single page.
- **File before approvals are granted.** Edgerton's petition was filed one day before its council approved a site plan, and a judge called it legislative. De Soto's arrived after two.
- **Draft for the future only.** The council cannot edit a petition ordinance, so a ban that reaches existing projects gives a city its strongest argument for refusing the whole thing.

None of these is a guarantee. They are the points on which De Soto's petition was rejected, and the first two have nothing to do with data centers.

**See also:** the [Digital Realty Astra campus dossier](/projects/digital-realty-astra-desoto-ks.html), the [El Dorado](/communities/el-dorado-ks.html) and [Emporia](/communities/emporia-ks.html) community pages, the [Kansas state page](/states/kansas.html), and the [moratorium tracker](/moratoriums.html). The full set of documents the council had in front of it is in the city's [public meeting folder](https://drive.google.com/drive/folders/1Sw9RYxUiph4NWmYwNOhwFe-MTayOXhwp).
""",
    },
    {
        "id": "yukon-oklahoma-moratorium-beltline-federal-lawsuit-2026",
        "art": "land",
        "section": "stories",
        "title": (
            "Yukon Paused Data Centers and Was Sued the Same Day. The "
            "Developer's Case Rests on a Land Contract the City Signed in 2025."
        ),
        "seo_title": "Yukon, Oklahoma Data Center Moratorium and Beltline Suit",
        "date": _dt.date(2026, 12, 28),
        "author": "GridWatch AI",
        "tags": ["Oklahoma", "Yukon", "Moratorium", "Lawsuit", "Beltline Energy",
                 "Land Sale"],
        "summary": (
            "Yukon, Oklahoma's council voted unanimously on Dec. 18 to pause "
            "large data center applications through July 31, 2027. The same "
            "day, a Beltline Energy affiliate asked a federal judge to enforce "
            "the 2025 agreement in which the city's own utility trust agreed "
            "to sell it 184.5 acres. Here is what the ordinance does, what "
            "the complaint is reported to ask for, and the dates that come next."
        ),
        "body": """
On Friday, Dec. 18, the Yukon City Council approved a temporary moratorium on
new data center applications. On the same day, a developer filed suit against
the city in federal court. The two events are connected by a document most
moratorium fights do not have: a purchase and sale agreement, signed in 2025,
in which the city's own municipal authority agreed to sell the developer the
land.

That makes Yukon, a suburb west of Oklahoma City, a useful case to read
closely. The question in front of the court is not whether a city may pause
development while it writes rules. It is what a city owes a buyer after it
has put promises about zoning into a contract.

A note on sourcing before the details. We could not open the City of Yukon's
website while preparing this post, so we have not read Ordinance 1503 or the
agenda packet directly, and we have not read the complaint itself. Everything
below comes from news reports that quote those documents, and each claim is
linked to the report it came from.

## What the council passed

The council approved Ordinance No. 1503 at a special meeting on Dec. 18, and
the moratorium stays in effect
[until July 31, 2027, or until new regulations take effect, whichever comes first](https://www.news9.com/data-centers-in-oklahoma/yukon-approves-temporary-moratorium-on-large-scale-data-centers),
according to News 9. The council also approved an emergency clause so the
ordinance took effect without the usual waiting period. FOX 25 (KOKH)
[reported the vote as unanimous](https://okcfox.com/news/local/yukons-city-council-approves-temporary-pause-on-data-center-development)
and said the city must present recommended regulations by May 31, 2027, after
studying water, wastewater, electricity, noise and traffic.

While the pause is in effect the city may not accept, process or approve
applications for the covered facilities. The ordinance itself states that, as
of Dec. 18,
["no complete application for a data center development approval is pending before the City,"](https://www.kgou.org/politics-and-government/2026-12-23/city-of-yukon-approves-temporary-data-center-moratorium)
as quoted by KGOU.

Two further details come from
[OpenOklahoma's summary of the meeting](https://yukon.myopenoklahoma.org/meetings/2026-12-18-city-council-special-dec-18-2026-058f4ea8-bb7d-49ce-92e9-984b66d4f088),
which is generated by software from the city's official recording and carries
its own warning that it may contain errors. It records both votes as 5-0. It
says the ordinance applies to facilities with a design load of 75 megawatts or
more, and that property owners can ask the council for an exemption through a
public hearing. We have not been able to confirm either point against the
ordinance text, so check them before relying on them.

One discrepancy in the coverage: The Oklahoman describes the measure as a
six-month moratorium, while the end date reported everywhere else, July 31,
2027, is about seven and a half months after the vote.

## What the council did not do

Before the vote, the developer asked to be left out. An attorney for Beltline
Energy
[asked the city in a letter to exempt the property](https://www.kgou.org/politics-and-government/2026-12-23/city-of-yukon-approves-temporary-data-center-moratorium)
covered by the purchase agreement, and a second attorney repeated the request
during public comment, noting that Oklahoma City had excluded certain
properties from its own moratorium. KGOU reports the letter warned that
damages could reach hundreds of millions of dollars, and that they would come
from the Yukon Municipal Authority's trust, which the city uses to supply
water, sewer and sanitation services. That is the developer's characterization
of the city's exposure, not a finding by anyone.

The council passed the ordinance without the exclusion.

## The contract behind the lawsuit

The plaintiff is BLE Landholdings LLC, an affiliate of Beltline Energy. It
filed in the U.S. District Court for the Western District of Oklahoma against
the City of Yukon and the Yukon Municipal Authority, and the case is
[assigned to Judge Timothy D. DeGiusti](https://www.publicradiotulsa.org/local-regional/2026-12-23/yukon-faces-lawsuit-after-data-center-moratorium),
according to Public Radio Tulsa.

The most detailed account of the complaint is
[The Oklahoman's, republished by Yahoo News](https://www.yahoo.com/news/us/articles/data-center-developer-sues-yukon-110622294.html).
According to that report, the complaint lays out this sequence:

- **August 2025.** The city adopted Ordinance 1479, making a data center a use
  permitted by right in the I-1 Light Industrial district. On Aug. 13, 2025,
  the council, sitting as the Yukon Municipal Authority, voted 4-1 to approve
  the purchase and sale agreement: 184.5 acres near Route 66 and Frisco Road
  at $85,000 per acre.
- **May 2026.** The council voted unanimously for Ordinance 1494, which
  changed data centers in the I-1 district from a by-right use to one
  requiring a special use permit.
- **Aug. 24, 2026.** Residents submitted an initiative petition to amend the
  city charter so that any data center would need a public vote. The city has
  set that question for a special election on April 6, 2027.
- **Dec. 15 to 18, 2026.** The developer's attorney sent the warning letter,
  the developer gave written notice of default over Ordinance 1494 on Dec. 17,
  and the moratorium passed on Dec. 18.

At $85,000 an acre, 184.5 acres comes to $15,682,500. News outlets have
rounded that both ways:
[News 9 reports about $15.7 million](https://www.news9.com/data-centers-in-oklahoma/data-center-federal-lawsuit-yukon-15-7-million-land-deal),
The Oklahoman $15.6 million.

The Oklahoman reports that the complaint cites Section 12(m) of the agreement,
in which the authority warranted that the project was permitted by right and
that "no action shall be taken while the agreement is in effect to change or
modify such zoning classification." It also cites Section 4, under which the
seller agreed "to cooperate with purchaser and provide reasonable assistance"
in "obtaining any necessary permits or approvals."

The developer says it has paid $200,000 in deposits and spent more than
$75,000 on engineering, environmental and related work, per
[News 9](https://www.news9.com/data-centers-in-oklahoma/data-center-federal-lawsuit-yukon-15-7-million-land-deal).
The figure of more than $1 billion per building on the planned campus is the
developer's own estimate.

## What the suit asks for, and what it does not

As described by The Oklahoman and by
[Public Radio Tulsa](https://www.publicradiotulsa.org/local-regional/2026-12-23/yukon-faces-lawsuit-after-data-center-moratorium),
the complaint asks the court to declare the agreement binding, to declare that
the authority must help obtain permits and direct an ordinance restoring data
centers as a by-right use, to shield the property from the special use permit
requirement, and to require city officials to carry out their obligations
regarding the Aug. 24 initiative petition. The Oklahoman reports the suit
seeks a declaratory judgment plus attorney's fees and costs.

The "hundreds of millions" figure appears in the attorney's letter, not, as
reported, in the relief the complaint requests. Residents repeating the larger
number at a meeting should be clear about which document it comes from.

We found no report of a ruling or an injunction. The city has not answered
publicly: a spokesperson
[declined to comment](https://www.publicradiotulsa.org/local-regional/2026-12-23/yukon-faces-lawsuit-after-data-center-moratorium)
because of the litigation.

## Three venues, three dates

The dispute is now running in three places at once.

1. **Federal court.** The developer's suit, described above.
2. **Canadian County District Court.** On Dec. 18 the municipal authority
   voted to ask the county court to interpret the agreement and the process
   used to approve it, and to retain the Oklahoma City firm Spencer Fane LLP.
   As of the morning of Tuesday, Dec. 22, the court clerk's office
   [said it had not received anything from the city](https://www.publicradiotulsa.org/local-regional/2026-12-23/yukon-faces-lawsuit-after-data-center-moratorium).
3. **The ballot.** The charter amendment requiring a public vote on data
   centers goes to voters on April 6, 2027, per The Oklahoman.

The dates to watch are April 6 (the charter vote), May 31 (recommended
regulations due) and July 31, 2027 (the latest the moratorium can run without
further action).

The politics around those dates have already shifted. Voters
[removed the mayor in a November recall election](https://www.kgou.org/politics-and-government/2026-12-23/city-of-yukon-approves-temporary-data-center-moratorium),
and the council named Rick Cacini mayor days later, KGOU reports.

## What this means outside Yukon

A moratorium usually pauses applications on land a developer bought from a
private owner. Yukon's is different because the city was the seller,
and the developer says the agreement came with written commitments about zoning.
Whether those commitments bind a later council, and whether a moratorium
counts as changing a "zoning classification," are the questions the courts
have been asked. Nobody has answered them yet.

For residents elsewhere, the practical point is narrow. If your city or its
utility trust has sold or optioned public land to a data center developer, the
purchase agreement is typically available through a public records request,
and its warranty and cooperation clauses are worth reading before a moratorium
vote, not after. In Yukon, the buyer's lawyers cited those clauses to the city
three days before the vote.

**See also:** the [Oklahoma state page](/states/oklahoma.html) for the state's
other pauses, including
[Oklahoma City](/communities/oklahoma-city-ok.html) and
[Luther](/communities/luther-ok.html), where
[News 9 reported](https://www.news9.com/data-centers-in-oklahoma/yukon-city-council-beltline-energy-data-center-project)
Beltline Energy was also pursuing a project, and the full [moratorium tracker](/moratoriums.html).
""",
    },
    {
        "id": "week-in-review-2026-12-27",
        "art": "review",
        "section": "stories",
        "title": (
            "Week in Review: Massillon Votes 9-0 Against a Data Center by "
            "Its High School, Spartanburg Approves a Seventh Under Its "
            "Moratorium's Own Exemptions, and Georgia Opens the First "
            "County Vote to Undo a Data Center Rezoning"
        ),
        "seo_title": "Massillon's 9-0 vote, Georgia referendum: week review",
        "date": _dt.date(2026, 12, 27),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Ohio", "South Carolina",
                 "Georgia", "Virginia", "Michigan", "Minnesota", "community",
                 "zoning"],
        "summary": (
            "Massillon, Ohio's city council needed a supermajority to kill "
            "a data center rezoning across from its high school, and got "
            "there 9-0. Spartanburg County, South Carolina approved its "
            "seventh data center in five weeks under exemptions written "
            "into the same moratorium that was supposed to pause its "
            "growth, and Coweta County, Georgia opened early voting in "
            "what may be the first U.S. county referendum to undo a data "
            "center's zoning approval. Plus: a fourth company sues Loudoun "
            "County over its data center pause, Solon Township's zoning "
            "ordinance fails to clear a seventh draft, and St. Cloud, "
            "Minnesota passes a moratorium before a single data center has "
            "even applied."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days, and what they
mean for communities. This week's throughline is how much daylight there
can be between a rule on paper and what it actually stops: a planning
commission's recommendation that still needed a unanimous council vote to
beat, a moratorium whose own exemptions let seven projects through anyway,
and a referendum built to settle by ballot a fight that, elsewhere this
week, is still being fought in a courtroom or a committee room.

---

### 1. Massillon, Ohio: City Council votes 9-0 against a data center across from its high school

**What happened:** On Dec. 21, Massillon City Council voted 9-0 to reject
Ordinance 106-2026, a rezoning of roughly 10 acres across from Washington
High School that would have cleared the way for a data center proposed by
developer LEG Centrum with electricity demand of up to 40 megawatts,
according to
[News 5 Cleveland (WEWS)](https://www.news5cleveland.com/news/local-news/oh-stark/massillon-city-council-unanimously-rejects-rezoning-for-proposed-data-center-near-washington-high-school).
Because the city's Planning Commission had endorsed the rezoning 6-0 in
October, defeating it required a three-fourths supermajority of the
nine-member council — so the unanimous vote wasn't just a win, it was the
only vote count that could have stopped the project. Ward 3 Councilman
Michael Gregg said he remains "extremely pro-data center" and wants
Massillon's "community and the citizens to benefit from the positive
things data centers can bring," but voted no anyway; Councilwoman-at-large
Holly Bryan-Huth said she didn't believe "any kind of data center would
need to be right across from our campus." LEG Centrum called it a missed
"great opportunity."

**Why it matters:** The decision doesn't ban data centers citywide — it
stops this one site, across from a high school — and council members have
said they may revisit the city's data-center zoning rules in 2027 to
decide what, if anything, belongs in Massillon's light-industrial
districts instead. For now, nothing is built or approved there.

**Context: a favorable planning-commission recommendation raises the bar a
council has to clear to reverse it.** Many zoning codes, Ohio's among
them, require a supermajority — often three-fourths — to overturn a
planning body's recommendation on a rezoning, precisely so a narrow
council majority can't casually undo a technical body's work. That rule
cuts both ways: it can protect a developer's win from a council that
changes its mind, but it also means that when every member opposes a
project anyway, as Massillon's did, there's no ambiguity about where the
city stands. Residents fighting a rezoning elsewhere should find out,
before the vote, whether their own council needs a simple majority or a
supermajority to go against the planning commission — the number of votes
needed to win is itself information worth having early. See the
[Ohio state page](/states/ohio.html), our
[moratorium tracker](/moratoriums.html), and our look at
[Ohio's new data center law, HB 176](/blog/ohio-hb-176-data-center-bill-what-it-does-2026).

*Source: [News 5 Cleveland (WEWS), Dec. 22](https://www.news5cleveland.com/news/local-news/oh-stark/massillon-city-council-unanimously-rejects-rezoning-for-proposed-data-center-near-washington-high-school)*

---

### 2. Spartanburg County, South Carolina: the council approves its seventh data center since mid-November — under exemptions to its own moratorium

**What happened:** Spartanburg County Council gave final approval on Dec.
21 to a data center at 300 Jones Road — a \$1.15 billion conversion of an
existing cryptocurrency-mining facility into high-performance computing
space, proposed by SC 1 Mining Site LLC — according to
[FOX Carolina](https://www.foxcarolina.com/2026/12/22/spartanburg-county-council-gives-final-approval-data-center-300-jones-road/).
It was the seventh data center project the council has approved since
Nov. 16 — three of them on Dec. 14 alone, all unanimous — even though the
county has had a 12-month moratorium on new data center applications in
place since Sept. 21, as
[FOX Carolina reported](https://www.foxcarolina.com/2026/09/22/spartanburg-county-council-passes-data-center-moratorium-with-several-amendments/)
when the moratorium passed. Every one of the seven has moved forward under
one of two exemptions written into the moratorium itself: one for
applications already filed before it took effect, and a second, broader
carve-out for qualifying projects in named industrial parks or on former
industrial sites, so long as data storage and processing is the primary
use and capacity stays at or below 65 IT megawatts — which is how the
Jones Road site, a former mining facility, qualified. At the Jones Road
hearing, most speakers objected, including to the timing of a vote held
five days before Christmas and to questions about the facility's water
use that went unanswered, FOX Carolina reported.
[404 Media](https://404media.co/south-carolina-county-bypasses-moratorium-approves-3-new-data-centers)
has described the pattern as the county "bypassing" its own pause.

**Why it matters:** A moratorium residents were told would pause the
county's data center growth has, in practice, paused almost none of it.
Seven approvals in five weeks under a rule with a headline ban is the
clearest sign yet that whatever protection the moratorium offers lives in
its exemption language, not its title.

**Context: a moratorium's exemptions decide what it actually stops.**
Spartanburg's ordinance formally bars new data center applications, but
its carve-out for qualifying projects on existing industrial sites, capped
at 65 megawatts, describes exactly the kind of project that's easiest to
bring forward quickly — a conversion of an already-permitted industrial
facility, not a greenfield campus. Before taking a county's moratorium as
a reason to stop watching its agenda, read the ordinance's exemption
section, not just its headline ban; the exemptions are usually where the
real policy lives. See the
[South Carolina state page](/states/south-carolina.html), the
[community page for Spartanburg County](/communities/spartanburg-county-sc.html),
and our [moratorium tracker](/moratoriums.html).

*Sources: [FOX Carolina, Dec. 22](https://www.foxcarolina.com/2026/12/22/spartanburg-county-council-gives-final-approval-data-center-300-jones-road/);
[FOX Carolina, Sept. 22](https://www.foxcarolina.com/2026/09/22/spartanburg-county-council-passes-data-center-moratorium-with-several-amendments/);
[404 Media](https://404media.co/south-carolina-county-bypasses-moratorium-approves-3-new-data-centers)*

---

### 3. Coweta County, Georgia: early voting opens in what may be the first U.S. county referendum to undo a data center rezoning

**What happened:** Early voting began Dec. 21 in Coweta County, Georgia on
a referendum that could overturn the county's approval of Project Sail, a
roughly \$17 billion data center campus planned for about 800 acres of
forest, with the vote itself set for Jan. 12, according to
[DeSmog](https://www.desmog.com/2026/12/21/first-u-s-county-data-center-referendum-begins-in-georgia/)
and
[Atlanta News First](https://www.atlantanewsfirst.com/2026/11/26/coweta-county-voters-decide-jan-12-17-billion-data-center-project/).
County commissioners approved Project Sail's rezoning on a 3-2 vote in
April, over planning staff's own finding that the proposal didn't match
the county's comprehensive land-use plan, the
[Atlanta Journal-Constitution reported](https://www.ajc.com/business/2026/04/coweta-votes-to-turn-this-800-acre-forest-into-17b-data-center-campus)
at the time. Opponents gathered enough signatures under Georgia law, which
lets residents of counties over 50,000 people force a referendum on a
county decision with signatures from at least 10% of registered voters, to
put the approval itself back on the ballot: a "yes" vote repeals the
rezoning and bans data centers in the county outright, while a "no" vote
leaves it and the existing rules in place, per DeSmog. A federal court
separately dismissed a lawsuit — brought by landowners tied to a different
proposal, Project Pegasus — that sought to block the referendum from
happening at all, Atlanta News First reported.

**Why it matters:** This is, by DeSmog's account, the first time a U.S.
county's voters have been asked to directly overturn a data center
rezoning at the ballot box, rather than through a council re-vote or a
courtroom ruling. A repeal would hand opponents elsewhere a template;
a defeat would show that forcing the vote isn't the same as winning it.

**Context: a citizen referendum and a council re-vote settle a fight
differently, even when they reach the same result.** A council can revisit
its own decision — the way Louisville traded its moratorium for a size cap,
or Lansing's board rescinded its own ban, both of which we've covered —
because the same body that decided stays in charge of deciding again.
Georgia's petition-triggered referendum law bypasses that body entirely and
puts the question straight to registered voters, which means a future
commission can't simply revisit the outcome at its next meeting the way it
could its own vote. Whether that makes Coweta's result more durable than a
council decision is exactly what the next few years will test — but the
mechanism itself, not just the outcome, is why other counties are watching
Jan. 12. See the [Georgia state page](/states/georgia.html), the
[community page for Coweta County](/communities/coweta-county-ga.html), and
our [moratorium tracker](/moratoriums.html).

*Sources: [DeSmog, Dec. 21](https://www.desmog.com/2026/12/21/first-u-s-county-data-center-referendum-begins-in-georgia/);
[Atlanta News First, Nov. 26](https://www.atlantanewsfirst.com/2026/11/26/coweta-county-voters-decide-jan-12-17-billion-data-center-project/);
[Atlanta Journal-Constitution, April 2026](https://www.ajc.com/business/2026/04/coweta-votes-to-turn-this-800-acre-forest-into-17b-data-center-campus)*

---

### 4. Loudoun County, Virginia: a fourth company sues over the data center pause — this time attacking the pause itself

**What happened:** US Kincora Purchaser LLC, an entity affiliated with
Corscale Data Centers and Affinius Capital, has sued Loudoun County
alleging that its pause on new data center and substation applications
amounts to an illegal moratorium under Virginia law, which bars localities
from enacting them, according to
[Patch](https://patch.com/virginia/ashburn/loudoun-county-faces-fourth-lawsuit-over-data-center-development-restrictions)
and
[Bisnow](https://www.bisnow.com/news/washington-dc/data-center/prologis-equinix-caught-in-crosshairs-of-loudoun-s-data-center-pause).
It's the fourth company to sue the county since the Board of Supervisors
approved the pause on Nov. 17, and the first to challenge the pause's
legality directly rather than a specific denial: Quantum Park LLC and OX
LLC are separately seeking a combined \$344 million over the county's
denial of two data center buildings and a substation, and Stack
Infrastructure has sued over a denied substation, according to
[WJLA](https://wjla.com/news/local/story/data-center-loudoun-county-lawsuit-substation-pause-board-of-supervisors-damages-ox-quantum-park-virginia-moratorium-land-use-taxes-complaints-public-technology).
Kincora's own project — an 80-megawatt data center in Sterling — is one of
28 pending legislative applications Bisnow has identified as affected by
the pause, the largest single share, seven, belonging to Prologis. County
Attorney Leo Rogers has told Bisnow the pause is legal but acknowledged a
"real threat of litigation" from applicants.

**Why it matters:** Four lawsuits in about five weeks, against the county
widely considered the most important address for data centers in the
country, means the question of whether a "pause" on processing
applications is legally different from a banned "moratorium" is no longer
academic — it's now in front of a judge, with hundreds of millions of
dollars attached.

**Context: what a local government calls its own policy is an argument,
not a fact a court has to accept.** Virginia law bars localities from
enacting outright moratoria on land-use applications, which is exactly why
Loudoun structured its action as a temporary "pause" on processing rather
than a formal ban. We saw the same move, with the opposite framing
problem, in Newark's one-year "moratorium" running up against New Jersey's
six-month statutory limit, which we
[covered Dec. 19](/blog/newark-one-year-data-center-moratorium-six-month-law-2026).
Whichever word a county picks for its own policy, what a court decides it
functions like is the only thing that actually matters once it's
challenged. See the [Virginia state page](/states/virginia.html), the
[community page for Loudoun County](/communities/loudoun-county-va.html),
and our moratorium tracker.

*Sources: [Patch, Dec. 23](https://patch.com/virginia/ashburn/loudoun-county-faces-fourth-lawsuit-over-data-center-development-restrictions);
[Bisnow](https://www.bisnow.com/news/washington-dc/data-center/prologis-equinix-caught-in-crosshairs-of-loudoun-s-data-center-pause);
[WJLA](https://wjla.com/news/local/story/data-center-loudoun-county-lawsuit-substation-pause-board-of-supervisors-damages-ox-quantum-park-virginia-moratorium-land-use-taxes-complaints-public-technology)*

---

### 5. Solon Township, Michigan: residents reject a zoning ordinance's seventh draft as still not enough

**What happened:** Hundreds of Solon Township residents turned out Dec. 18
to oppose the seventh draft of the township's proposed data center zoning
ordinance, telling commissioners it still doesn't go far enough on lot
size and setbacks, according to
[FOX 17 (Grand Rapids)](https://www.fox17online.com/news/local-news/grand-rapids/solon-township-neighbors-push-back-on-seventh-draft-of-data-center-zoning-ordinance-call-for-stronger-rules).
Commissioners didn't vote on the draft or announce when they'd take it up
again. The township's six-month data center moratorium, adopted in part to
give commissioners time to write permanent rules, expired in August; a
fifth draft was tabled that same month, and the ordinance has since gone
through a sixth and now seventh version without reaching a vote.

**Why it matters:** Seven drafts without a vote, after the moratorium
meant to produce one has already lapsed, means Solon Township currently
has no zoning rule written specifically for data centers at all — not a
weak one, none. Whatever eventually passes will apply only to proposals
not yet filed; anything submitted in the meantime is evaluated under
whatever general zoning predates the fight.

**Context: when a moratorium expires before the rule it was meant to
produce, the gap is filled by whatever zoning already existed, not by a
regulatory vacuum.** A moratorium buys time to write a new rule; it
doesn't extend itself once its clock runs out, and Solon Township's has
now run out without a replacement reaching a vote twice over. That matters
because of what fills the gap: general industrial or commercial zoning
language usually written with a warehouse or a factory in mind, not a
server hall's water and power draw. A draft that keeps failing to clear
committee is, in the meantime, not law — which is a different thing from
there being no applicable rule at all. See the
[Michigan state page](/states/michigan.html), the
[community page for Solon Township](/communities/solon-township-mi.html),
and our [moratorium tracker](/moratoriums.html).

*Source: [FOX 17 (Grand Rapids), Dec. 19](https://www.fox17online.com/news/local-news/grand-rapids/solon-township-neighbors-push-back-on-seventh-draft-of-data-center-zoning-ordinance-call-for-stronger-rules)*

---

### 6. St. Cloud, Minnesota: the council reverses course and passes a one-year data center moratorium, 7-0

**What happened:** St. Cloud City Council voted 7-0 on Dec. 21 to adopt a
one-year moratorium on new data center land-use applications and most
building permits, according to
[KNSI](https://knsiradio.com/2026/12/21/st-cloud-city-council-approves-one-year-data-center-moratorium-in-7-0-vote/)
and [WJON](https://wjon.com/st-cloud-data-center-moratorium-2/). It's a
reversal of sorts: in November, the same council split 4-3 just to agree
to consider a moratorium at all, after voting down a separate set of
proposed data center rules outright. The moratorium takes effect 30 days
after the vote — around Jan. 20, 2027 — and ends automatically once the
city adopts permanent rules, or after a year if it doesn't; extending it
further would require another council vote. Community Development
Director Matt Glaesman said developers have inquired about sites in the
city, but no formal large-scale data center proposal has actually been
filed. St. Cloud joins neighboring Waite Park and St. Joseph, both of
which already passed their own one-year moratoriums.

**Why it matters:** St. Cloud passed its pause before a single application
was on file — the opposite sequence from Massillon's high-school rezoning
fight or Spartanburg's exemption-driven approvals above, both of which
show what happens once a specific project is already moving through a
process built for something else.

**Context: whether a moratorium arrives before or after a specific project
is filed changes who it's actually protecting.** A pause adopted
preemptively, like St. Cloud's, gives a city time to write rules without an
active applicant's clock running or one site's politics distorting the
debate. A pause adopted in reaction to a filed or rumored project — the
more common pattern across this site's moratorium tracker — has to move
fast enough to freeze that specific application before it's approved, and
often arrives too late to do even that. Both are legal uses of the same
tool; only one of them is actually ahead of the problem it's meant to
solve. See the [Minnesota state page](/states/minnesota.html), the
[community page for St. Cloud](/communities/st-cloud-mn.html), and our
[moratorium tracker](/moratoriums.html).

*Sources: [KNSI, Dec. 21](https://knsiradio.com/2026/12/21/st-cloud-city-council-approves-one-year-data-center-moratorium-in-7-0-vote/);
[WJON](https://wjon.com/st-cloud-data-center-moratorium-2/)*

---

### What to watch next week

- **Massillon, OH** — whether LEG Centrum appeals, refiles elsewhere in the
  city, or whether council follows through on revisiting data-center
  zoning for light-industrial land in 2027
- **Spartanburg County, SC** — whether more projects move forward under
  the moratorium's exemptions before it expires in June 2027, and whether
  critics succeed in narrowing the carve-outs
- **Coweta County, GA** — the Jan. 12 referendum vote itself, and the
  turnout and margin
- **Loudoun County, VA** — whether more of the 28 paused applications turn
  into lawsuits, and any court ruling on whether the pause functions as an
  illegal moratorium
- **Solon Township, MI** — whether commissioners schedule a vote on the
  seventh draft, or produce an eighth
- **St. Cloud, MN** — the Jan. 20, 2027 effective date, and whether the
  city starts drafting permanent rules before the moratorium's one-year
  clock runs out

---

*Every Sunday we cover the week's most important data center stories,
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "new-york-data-center-law-signed-20-mw-text-36-mw-deal-2026",
        "art": "moratorium",
        "section": "stories",
        "title": (
            "Hochul Signed New York's Data Center Law. The Text She Signed "
            "Says 20 Megawatts. The Deal She Announced Says 36."
        ),
        "seo_title": "New York data center law: 20 MW signed, 36 MW promised",
        "date": _dt.date(2026, 12, 25),
        "author": "GridWatch AI",
        "tags": ["New York", "moratorium", "state law", "Hochul",
                 "chapter amendment", "community benefits", "tax breaks"],
        "summary": (
            "Governor Hochul signed the Responsible Data Center Development "
            "Act on Dec. 23 as Chapter 595. The bill text on the Assembly's "
            "site pauses state permits for data centers of 20 megawatts or "
            "more for one year. The agreement the governor announced the "
            "next morning uses 36 megawatts and a different clock, and its "
            "language has not been published. Lawmakers are due to vote on "
            "it in January."
        ),
        "body": """\
New York now has a data center statute, not just an executive order. The
Assembly's record for the Responsible Data Center Development Act shows it was
[signed on Dec. 23, 2026 as Chapter 595](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A11560&term=2025&Summary=Y&Actions=Y&Memo=Y&Text=Y),
twelve days after it was delivered to the governor and more than six months
after both houses passed it on June 4.

The next morning the governor's office
[announced the signing](https://www.governor.ny.gov/news/governor-hochul-signs-nations-strongest-data-center-protections-law)
and described what the law does. That description does not match the bill text
in several places, and the difference is not a mistake. Governor Hochul signed
the bill under an agreement with legislative leaders to change it. Those
changes, called a chapter amendment, are a separate bill that lawmakers
[will take up when they return in January](https://gothamist.com/news/ny-gov-hochul-cuts-deal-to-sign-data-center-moratorium-bill),
Gothamist reported. The same report says the governor's memo summarizing the
deal did not lay out the specific language.

So a New York resident reading about this law is looking at two documents: a
published text that was signed, and a summary of a replacement that has not
been published. If you plan to cite either one at a town board meeting, you
need to know which is which.

## What the signed text says

Everything in this section comes from the
[bill text on the Assembly's site](https://nyassembly.gov/leg/?default_fld=&leg_video=&bn=A11560&term=2025&Summary=Y&Actions=Y&Memo=Y&Text=Y),
A.11560, the version both houses passed.

- **Who is covered.** A "data center" is a facility with a peak demand of 1
  megawatt or more used for computing, data processing, web hosting or
  streaming support, counting all facilities under common ownership or control
  at the same site. A "large data center" is one with a peak demand of 20
  megawatts or more. Facilities controlled by a public research institution
  and used for research are excluded.
- **The pause.** The Department of Environmental Conservation may not issue a
  permit, certificate, registration, license or other approval to a large data
  center "prior to one year after the effective date." Section 12 says the act
  takes effect immediately. Two exceptions: modifications and renewals of
  permits already issued, and large data centers that started construction on
  or before the effective date.
- **Hearings.** No DEC approval unless the data center has held at least one
  in-person public hearing in a host community at least three months earlier,
  with 30 days' notice. The notice has to include projected energy and water
  use and the state and local incentives the project is seeking or has already
  been awarded. The developer pays for the hearing.
- **A statewide study.** DEC must prepare an environmental impact report on
  data centers covering electricity, water, land, air and noise pollution,
  electronic waste and public subsidies. The draft gets at least 120 days of
  public comment and hearings in at least five regions. The final report is
  due within 18 months.
- **A separate rate class.** The Public Service Commission must require
  electric, gas and water utilities to create a service classification for
  large data centers that assigns the cost of serving them "entirely among
  such classification," and must make sure those classes are fully in place by
  June 1, 2030.
- **Renewable power.** Data centers of 5 megawatts or more must show that at
  least one-third of their electricity comes from renewable systems for 2030
  through 2034, two-thirds for 2035 through 2039, and 90 percent from 2040 on.
- **Host community benefits.** New large data centers must fund a program for
  residential energy equipment and community infrastructure in the host
  community, on terms the PSC sets in a proceeding it must open within 90
  days.
- **Labor.** Construction of data centers of 5 megawatts or more is subject to
  prevailing wage and apprenticeship requirements.

## What the governor's office says the deal is

The [governor's announcement](https://www.governor.ny.gov/news/governor-hochul-signs-nations-strongest-data-center-protections-law)
describes "the agreement reached between the Governor and the Legislature."
Set against the text above, four things move.

| | Signed text (A.11560) | Agreement as announced |
|---|---|---|
| Size that triggers the permit pause | 20 MW or more | 36 MW or more |
| How long the pause lasts | One year from the effective date | Six more months, starting when the state finishes its ongoing environmental review |
| Renewable electricity | 5 MW or more: one-third in 2030, two-thirds in 2035, 90% in 2040 | 20 MW or more: at least 70% by 2040 |
| Public hearings | At least one, in at least one host community | At least two in each host community, for 36 MW and over |

The announcement also lists terms that are not in the signed text at all:

- Hyperscale data centers would contribute "at least $1 million per megawatt
  of power usage" to a community investment fund, and data centers of 36
  megawatts or more would have to sign a legally binding benefits agreement
  before DEC approves any permit. The announcement does not say whether the $1
  million per megawatt is paid once or over time.
- State sales tax breaks would end for data centers of 20 megawatts or more.
- Data centers of 20 megawatts or more would no longer qualify for discounted
  hydropower or financial incentives from the New York Power Authority.
- Local tax exemptions through industrial development agencies would stay
  available, with new recapture provisions, and new construction would need a
  project labor agreement to get them.
- Developers would have to notify affected communities when they file an
  interconnection request.

Politico [quoted the governor's approval memo](https://www.yahoo.com/news/politics/articles/hochul-signs-data-center-moratorium-150152636.html)
as saying that "many parts of this bill were duplicative" of work her agencies
are already doing. We could not open the memo itself. The Assembly's record
lists it as Approval Memo 110, and the state Senate's bill page refused our
request, so every description of the memo here is secondhand.

## Two clocks

The signed text counts one year from the day it took effect. The agreement
counts from something else. The governor's office says the extra six months
"will take effect following the completion" of the environmental review
Hochul ordered in July under
[Executive Order 62](https://www.governor.ny.gov/executive-order/no-62-establishing-temporary-moratorium-data-centers-new-york-while-state-develops),
and that until then the executive order's pause on DEC discretionary permits
stays in place.

That makes the end date an estimate, not a date. Senator Kristen Gonzalez,
the Senate sponsor, [told Gothamist](https://gothamist.com/news/ny-gov-hochul-cuts-deal-to-sign-data-center-moratorium-bill)
the review is expected to be finished in July, which is how the sponsors and
the governor arrive at "through 2027." If the review finishes later, six
months after it is later too. If you are tracking a specific project, watch
for the review's completion rather than a calendar date.

## Who falls in the gap

Under the announced agreement, size decides which rules reach a project.
A proposal between 20 and 36 megawatts would lose state sales tax breaks and
Power Authority incentives and face the 2040 renewable requirement, but would
sit below the permit pause, the two-hearing requirement and the binding
benefits agreement. A proposal under 20 megawatts would sit below all of
them.

Assemblymember Anna Kelles raised that point in a statement
[Politico reported](https://www.yahoo.com/news/politics/articles/hochul-signs-data-center-moratorium-150152636.html),
saying the thresholds could leave some communities unprotected from smaller
projects. She also said the state's environmental agency is not empowered to
issue regulations after it finishes its report.

Whether a campus built in phases counts as one facility will depend on a
definition nobody outside the negotiation has seen. The signed text combines
facilities under common ownership or control at the same site.
[FingerLakes1 noted](https://www.fingerlakes1.com/2026/12/24/hochul-signs-data-center-law-protections-limitations/)
that how the chapter amendment handles that definition will decide whether a
campus is evaluated whole.

## What neither version does

Both the signed text and the announced agreement act on state permits, state
tax breaks and utility rates. Neither one, as published or described, changes
what a town board or county legislature can do with its own zoning. A local
moratorium, a local ban and a local site plan review remain local decisions,
with their own rules. Lansing learned that this month, when a
[landowner protest petition forced the town to undo its ban](/blog/week-in-review-2026-12-20).

## The reaction, briefly

The Assembly sponsor, Didi Barrett, called the result a compromise and said,
in the statement Politico reported, "I am disappointed that we did not get
more of what was in our original bill, especially stronger guardrails for
host communities." Food & Water Watch's New York director said the governor
"sold us out." The Business Council of New York State said the law sends a
message that the state is "not, despite its claims to the contrary, open for
business." Environmental Advocates NY called the extended pause "a step
forward." All four are quoted in
[Politico's report](https://www.yahoo.com/news/politics/articles/hochul-signs-data-center-moratorium-150152636.html).

## What to do with this

- **Cite the chapter, not the press release.** Chapter 595 of the Laws of
  2026 is the law. The governor's announcement is a summary of an agreement.
- **Do not quote the 36-megawatt threshold, the $1 million per megawatt or
  the two-hearing rule as enacted law yet.** They are terms of a deal. Read
  the chapter amendment when it is introduced and check each one against it.
- **Do not assume the 20-megawatt text will survive either.** The sponsors
  and the governor have both said it will be changed.
- **Ask your town attorney one question now:** if a developer files with DEC
  before the amendment passes, which threshold does the department apply? We
  have not found a published answer.

Lawmakers return in January, and the governor's State of the State address is
scheduled for Jan. 20, Politico reported. We will read the chapter amendment
against the governor's summary when its text is public.

**See also:** the [New York state page](/states/new-york.html) for projects,
moratoriums and contacts; the [moratorium tracker](/moratoriums.html); our
[original post on Executive Order 62](/blog/ny-moratorium-eo62-2026); and
[state data center laws](/data-center-laws.html).
""",
    },
    {
        "id": "vineland-dataone-consent-order-settlement-2026",
        "art": "oversight",
        "section": "stories",
        "title": (
            "New Jersey Announced a $2 Million DataOne Settlement. The "
            "Consent Order Settles the Original Fine for $268,000 and Lets "
            "42 Generators Run Until April."
        ),
        "seo_title": "Vineland DataOne settlement: what the consent order says",
        "date": _dt.date(2026, 12, 24),
        "author": "GridWatch AI",
        "tags": ["Vineland", "New Jersey", "DataOne", "air permits",
                 "enforcement", "gas generators", "NJDEP"],
        "summary": (
            "On December 21 New Jersey announced that DataOne will pay "
            "nearly $2 million over the unpermitted gas generators at its "
            "Vineland data center. We read the nine-page consent order. The "
            "September fine of $1,072,000 is settled for $268,000, the "
            "engines get until April 16 to leave, and the order's dollar "
            "figure does not match the state's own press release."
        ),
        "body": """
On December 21, Governor Mikie Sherrill and the New Jersey Department of
Environmental Protection announced that DataOne will pay
[nearly $2 million](https://dep.nj.gov/newsrel/26_0058/) over the natural-gas
generators it installed and ran without air permits at its Vineland data
center. About twenty outlets carried the number that day.

DEP also published the agreement itself, a nine-page
[Administrative Consent Order](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf).
We read it. It answers several questions that were open after the
[September fine](/blog/vineland-dataone-fine-order-2026), and in a few places
it says something different from the announcements about it. Here is what
the order says.

One thing to keep in mind throughout: a consent order is a negotiated
settlement. Paragraph 29 states that neither signing it nor paying the
penalty is
[an admission of liability](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
by DataOne.

## What happened between September and December

The order fills in three facts that were not public before.

First, DataOne contested the September fine. The order says the company
[requested a hearing on October 20](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
and that the request was timely. By signing the consent order, DataOne
withdraws that request "with prejudice," which means it cannot bring it
back.

Second, DEP went back. On November 10 inspectors found
[58 engines installed and 51 of them running](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf).
That was seven weeks after the fine. DEP's release says
[four of the original 62](https://dep.nj.gov/newsrel/26_0058/) had been
removed before the settlement.

Third, DataOne did apply for a permit. The order refers to permit
application PCP260004 and tells the company to
[withdraw it](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
once every engine is off the site. So the settlement does not end with a
permit for the generators. It ends with the generators gone and the
application pulled.

## The money, line by line

The order has three payments. They are worth separating, because the
announcements added them together.

- **$268,000** "in settlement of the violations cited in" the September
  order (paragraph 11). That order had assessed
  [$1,072,000](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf).
  The settled amount is one quarter of it.
- **$218,000** for "ongoing violations" from September until December 2026,
  which the September order did not cover (paragraph 12).
- **$1,458,000** to DEP's Environmental Mitigation Project fund
  (paragraph 15).

The first two add up to the $486,000 penalty in the announcements. Both are
due within 30 days of the order being signed. Both signatures are dated
December 16, which by our count puts the due date at January 15, 2027.

All three add up to $1,944,000. That is not the figure in DEP's release.
The release says the mitigation payment is
[$1,485,000 and the total $1,971,000](https://dep.nj.gov/newsrel/26_0058/).
The order says $1,458,000, and says it twice. The governor's own release
gives the mitigation payment as
[$1.45 million](https://www.insidernj.com/press-release/for-immediate-release-december-21-2026-governor-sherrill-announces-dataone-will-pay-nearly-2-million-to-state-for-vineland-data-center-violations/).
The signed order is the binding document. If you cite a total, cite the
order's, and say where it comes from.

DEP headlined the settlement as "nearly twice" the original penalty. That
is true of the total DataOne will pay. It is not true of the penalty. The
penalty for the violations in the September order went down, from
$1,072,000 to $268,000, and the larger share of the money is the mitigation
payment. The
[New Jersey Monitor](https://newjerseymonitor.com/2026/12/21/vineland-data-center-fine/)
reported the fine as negotiated down. Both descriptions come from the same
three numbers.

## The schedule: what "remove" means and when

Paragraph 8 sets two dates.

- By **January 1, 2027**, DataOne "must remove 16" of the engines.
- By **April 16, 2027**, "all engines used to provide power for any onsite
  operation," including construction and commissioning, "must be removed
  from the site."

The press releases describe the January 1 step as
[stopping operations](https://dep.nj.gov/newsrel/26_0058/) on 16
generators. The order's word is "remove."

Between those dates, the other 42 engines may stay and may run. The order
does not tell DataOne to switch them off. It charges for them instead:
[$2,000 a month for every engine installed and $2,000 a month for every engine operated](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf),
from January 1 through April 16 (paragraph 13). DEP's release puts the most
this can come to at
[$672,000](https://dep.nj.gov/newsrel/26_0058/). That matches 42 engines at
$4,000 a month for four months. By our arithmetic it works out to roughly
$130 per engine per day.

Missing a deadline costs far more than meeting it slowly:

- An engine among the 16 that is still there after January 1 draws
  [$4,000 per day](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
  (paragraph 23).
- Any engine still on site after April 16 draws
  [$10,000 per day](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
  (paragraph 24).

Both are on top of the monthly charge. Neither is a shutdown order. What
the order provides after April 16 is a daily penalty, plus DEP's reserved
rights: it may terminate the agreement if DataOne violates it and take
"any additional enforcement action it deems necessary" (paragraph 47), and
if DataOne defaults DEP may go to Superior Court to collect
[the full amount](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
of the September penalty (paragraph 14).

The deadlines can move. Under the force majeure section, DEP may extend
them for delays caused by "fire, flood, riot, strike, or other
circumstances beyond the control of" DataOne. The order narrows that:
higher costs "shall not be a basis for an extension of time," and a contractor's
breach, "expressly including" supply problems for materials, does not
automatically count.

## What replaces the engines

Paragraph 8D says primary power for the site "will be provided by
individual fuel cells, and each fuel cell must meet the exemption criteria
specified in N.J.A.C. 7:27-8.2(d)11."

The order does not explain those criteria or say what the fuel cells are
exempt from. That is a question worth putting to DEP in writing, because
the answer decides whether the site's permanent power source goes through
an air permit review at all. The Vineland Planning Board approved
[300 MW of Bloom Energy fuel cells](https://whyy.org/articles/vineland-planning-board-approves-data-center-plan/)
in August. WHYY reported this week that the developers' timeline for
installing them
[is unclear](https://whyy.org/articles/vineland-data-center-fine-environmental-violations/).
The order sets a date for the engines to leave. It sets no date for the
fuel cells to arrive.

## The $1,458,000 mitigation payment

This is the largest piece and the least defined. Paragraph 15 says the
money will "finance grants for environmental mitigation projects that are
designed to alleviate the environmental harm caused by the alleged
violations." DEP "will use its best efforts" to spend it within the city
of Vineland. If no projects are found there, projects "adjacent to the
city" will be considered.

Two details matter for residents. The order says
["any project will be subject to citizen review and public input will be solicited."](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
It does not say how, when, or who decides. And the payment is due within
60 days of the order taking effect, which by our count is mid-February
2027. No project list exists yet. WHYY reported that the details
[remain unclear](https://whyy.org/articles/vineland-data-center-fine-environmental-violations/).

If DataOne publicizes anything the fund pays for, the order requires it to
state "in a prominent manner" that the project is part of an enforcement
settlement.

## What the order does not cover

It does not mention noise. The order is about two air permit rules, and
nothing in it addresses sound levels. The
[federal class action](/blog/vineland-class-action-microsoft-nebius-dataone-complaint-2026)
filed on December 2 is a separate matter.

It does not close off further enforcement. DEP may act on matters outside
the order's findings (paragraph 40) and may raise these findings in other
proceedings (paragraph 30).

It does not end if the site changes hands. DataOne must give a successor
30 days' notice of the order, and any sale or lease has to bind the new
party to it (paragraph 42).

## What people are saying about it

DataOne confirmed the agreement and called the generators "temporary
engines." "We appreciate the Department's constructive engagement
throughout the process," a company officer told the
[New Jersey Monitor](https://newjerseymonitor.com/2026/12/21/vineland-data-center-fine/).

DEP Commissioner Ed Potosnak said the order
["sends a clear message"](https://dep.nj.gov/newsrel/26_0058/) and secures
money for projects in the community.

Climate Revolution Action Network and Sustain SJ called it
["pay-to-pollute."](https://www.insidernj.com/press-release/pay-to-pollute-advocates-condemn-dataone-settlement-that-allows-vineland-data-center-to-keep-running-gas-generators-for-months/)
Their statement says New Jersey courts have ruled against DEP using
settlements in place of required permits. The statement does not name a
case, and we have not verified that claim. Matt Williams of Sustain SJ
noted that DEP first inspected the generators in July and that the same
problem will carry into the new year. Tiffany Leone-Vespa, who lives about
a mile from the site, told
[WHYY](https://whyy.org/articles/vineland-data-center-fine-environmental-violations/)
that the noise and pollution continue "24 hours a day, seven days a week."

## Dates to watch

- **January 1, 2027.** Sixteen engines must be gone. The $4,000-per-day
  penalty applies to any that are not.
- **Mid-January.** The $486,000 in penalties is due, by our count from the
  December 16 signatures.
- **February 1.** DataOne's first monthly progress report to DEP is due.
  Each report must include
  ["how many and which engines were operated"](https://dep.nj.gov/wp-content/uploads/dep-aco-dataone-nea260001-75894.pdf)
  each day, and a dated list of engines removed. The order does not say
  DEP will publish these reports. They are filed with the Bureau of Air
  Compliance and Enforcement – Southern, in Camden, under enforcement ID
  **NEA260001-75894**, and that ID is what to put on a records request.
- **Mid-February.** The $1,458,000 mitigation payment is due.
- **April 16, 2027.** Every engine must be off the site. The penalty for
  any that remain is $10,000 per day.

## What is still not public

The order does not show how DEP arrived at $268,000 or $218,000. It does
not say when permit application PCP260004 was filed. It does not say how
DEP will run the public input on the mitigation money, and it does not say
what happens to the site's power supply if the fuel cells are not ready
when the engines have to leave.

---

**See also:** [Vineland community briefing](/communities/vineland-nj.html) ·
[DataOne / Nebius project dossier](/projects/microsoft-nebius-new-jersey.html) ·
[What the September fine order said](/blog/vineland-dataone-fine-order-2026) ·
[What the class-action complaint asks for](/blog/vineland-class-action-microsoft-nebius-dataone-complaint-2026) ·
[New Jersey state page](/states/new-jersey.html)
""",
    },
    {
        "id": "ohio-hb-176-data-center-bill-what-it-does-2026",
        "art": "money",
        "section": "stories",
        "title": (
            "Ohio Sent a 68-Page Data Center Bill to the Governor. It Caps "
            "New Tax Breaks, Leaves the Old Ones Alone, and Says Nothing "
            "About Zoning."
        ),
        "seo_title": "Ohio HB 176: what the data center bill does and doesn't",
        "date": _dt.date(2026, 12, 21),
        "author": "GridWatch AI",
        "tags": ["Ohio", "state legislation", "tax breaks", "ratepayers",
                 "water", "nondisclosure agreements", "HB 176"],
        "summary": (
            "Ohio lawmakers passed House Bill 176 before dawn on Dec. 17 and "
            "it reached the governor on Dec. 21. We read the enrolled text "
            "and the Legislative Service Commission's fiscal note. New data "
            "centers get a fixed 50% sales tax break instead of up to 100%, "
            "a per-megawatt tax starts at $25,000, not the $50,000 first "
            "reported, and existing deals are untouched. The bill does not "
            "mention zoning or moratoriums."
        ),
        "body": """Ohio's legislature finished its session by passing the state's first broad data center law. The [Senate approved Amended Substitute House Bill 176 by 22-10 and the House concurred 53-40](https://www.legislature.ohio.gov/legislation/136/hb176/votes) in a session the legislature records as Dec. 16; the House vote came [a little before 4 a.m. on Dec. 17](https://ohiocapitaljournal.com/2026/12/17/ohio-lawmakers-send-sweeping-data-center-bill-to-governor/), according to the Ohio Capital Journal. The legislature's [status page](https://www.legislature.ohio.gov/legislation/136/hb176/status) shows the bill was sent to Gov. Mike DeWine on Dec. 21. As of that date the page records no signature or veto.

The data center language was drafted as House Bill 646 and moved into HB 176, a bill about a regulatory sandbox program, in the final hours. That is why the [enrolled bill](https://search-prod.lis.state.oh.us/api/v2/general_assembly_136/legislation/hb176/06_EN/pdf/) runs 68 pages and why some early coverage describes a version that had already changed. This post works from the enrolled text and two documents the Legislative Service Commission dated Dec. 17: its [fiscal note](https://www.legislature.ohio.gov/download?key=29669) and its [synopsis of the Senate floor amendments](https://www.legislature.ohio.gov/download?key=29670). [WSYX reported](https://local12.com/news/local/ohio-lawmakers-approve-data-center-bill-with-50-tax-break-cap-governor-dewine-lawmakers-legislation-ohio-economy-community-support-opponents-new-requirements) that the restrictions take effect 90 days after the governor signs.

If you live near a proposed site in Ohio, here is what the bill would and would not change.

## The sales tax break: smaller, but no longer optional

Ohio exempts data center equipment and construction materials from sales tax under agreements with the state's Tax Credit Authority. [News 5 Cleveland, citing Department of Taxation figures](https://www.news5cleveland.com/news/politics/ohio-politics/ohio-lawmakers-finally-put-some-regulations-on-data-centers), put the 2025 cost at almost $1.57 billion.

Under current law the authority may grant an exemption of up to 100%, or refuse one. HB 176 changes both halves of that. The [bill](https://search-prod.lis.state.oh.us/api/v2/general_assembly_136/legislation/hb176/06_EN/pdf/) fixes the exemption at 50% and says the authority "shall" enter an agreement with any applicant that meets the criteria. The [fiscal note](https://www.legislature.ohio.gov/download?key=29669) describes this as removing the authority's discretion, and it adds context that cuts against the idea of a simple halving: the authority granted 100% from 2014 to 2018, tended toward 75% from 2020 through 2023, and in recent years most often approved 50%.

To qualify, a data center drawing more than 25 megawatts must either offset its grid consumption with its own power arrangements or build on a cleaned-up brownfield, in a vacant building, or on a former coal mine.

The change applies to applications filed after the effective date. Existing agreements stay as they are. The fiscal note says Amazon, Google, Meta and Microsoft all hold 100% exemptions. The [Statehouse News Bureau reported in June](https://woub.org/2026/06/15/debate-tax-breaks-stalls-new-data-center-laws-ohio/), from Department of Development contract documents, that the agreements for Amazon, Meta and Google run through at least 2055, 2056 and 2058. House Democratic leaders cited this in opposing the bill, the [Ohio Capital Journal reported](https://ohiocapitaljournal.com/2026/12/17/ohio-lawmakers-send-sweeping-data-center-bill-to-governor/).

## Local property tax abatements: a 50% cap and a per-megawatt tax

This is the part a township trustee or county commissioner will deal with directly. For abatements authorized after the effective date, the [bill](https://search-prod.lis.state.oh.us/api/v2/general_assembly_136/legislation/hb176/06_EN/pdf/) does three things:

- A data center under 25 megawatts cannot receive most local property tax exemptions at all.
- A larger one can have no more than 50% of the increased property value exempted.
- Any data center that takes a new local abatement must sign an "enhanced community benefit agreement" with every county, township and municipality it sits in, and pay an annual tax of at least $25,000 per megawatt of peak demand capacity for as long as the abatement runs. Local officials can negotiate a higher rate.

**The number matters.** Some coverage on the morning of passage, including [WSYX's](https://local12.com/news/local/ohio-lawmakers-approve-data-center-bill-with-50-tax-break-cap-governor-dewine-lawmakers-legislation-ohio-economy-community-support-opponents-new-requirements), reported the tax as $50,000 per megawatt. The enrolled text says "not less than twenty-five thousand dollars." The [Ohio Capital Journal](https://ohiocapitaljournal.com/2026/12/17/ohio-lawmakers-send-sweeping-data-center-bill-to-governor/) reported that a Senate committee lowered the figure from $50,000 to a $25,000 floor before the vote. By our arithmetic, a 100-megawatt campus with a new abatement would owe at least $2.5 million a year.

That money cannot go to the general fund. It must be used to cut property taxes on owner-occupied homes, first in the township or municipality where the data center sits, then in the overlapping school district, then in the rest of the county. It would appear on tax bills as the "Data Center Community Benefit Credit." A data center that takes no local abatement does not pay this tax.

Separately, the bill requires every privately owned data center over 25 megawatts to sign a payment agreement with its county, unless it already has a written payment agreement with a local government. (Certain projects tied to federally owned land under leases signed before the effective date are also excluded.) Here the bill sets no minimum. The [fiscal note](https://www.legislature.ohio.gov/download?key=29669) says so directly: the amount is whatever the county negotiates. A quarter of the revenue must go to capital costs for housing, infrastructure or community spaces, and none of it may pay for the county's operating expenses or employee compensation, a restriction Sen. Kent Smith, D-Euclid, criticized on the Senate floor, according to the Capital Journal. If a county has not signed within 182 days of a township or city asking it to, the township or city can sign its own agreement. The catch is in the wording: the resolution that starts that clock must express support for the data center.

## The $150 statewide credit depends on money that may not arrive

Supporters described the bill as property tax relief for every homeowner. The mechanism is this: state sales tax collected on data center equipment is diverted from the general fund to a new Property Tax Reduction Fund. Each April starting in 2028, the tax commissioner checks whether the fund can cover a $150 credit for every owner-occupied home in the state. If it can, the credit is applied. If it cannot, it is not.

The [fiscal note](https://www.legislature.ohio.gov/download?key=29669) estimates that would take about $502 million a year, with the first credits possible on bills payable in 2029. It also notes that because the four largest operators are fully exempt from sales tax, the fund's revenue has to come from spending by other companies. The same note says the general fund "could plausibly lose hundreds of millions of dollars per year" to the diversion.

## Electricity: a separate rate class and a bring-your-own-power rule

The bill defines a data center, for utility purposes, as a facility needing more than 25 megawatts. For those:

- Each electric distribution utility without an approved data center tariff must file one with the Public Utilities Commission within 60 days of the effective date, putting data centers in their own rate class.
- The direct costs of distribution and generation service to data centers, and the full cost of transmission built for them, must be recovered only from data center operators. The bill says no other customer shall pay them.
- A new data center over 100 megawatts, or over 500 megawatts if it is on a brownfield, vacant space or former coal mine, must be supplied by sources that offset what it takes from the grid: its own generation, a power purchase agreement, co-located load, or accredited on-site storage.
- Costs for water, wastewater and road infrastructure built for a data center must also be recovered from the operator.

Data centers already energized are exempt from the tariff and offset rules unless they make what the commission judges a material capacity increase. Contracts signed before the effective date are exempt from the infrastructure rule.

## Water: reporting and testing, not limits

Data center owners must report consumptive water use quarterly to the Division of Water Resources and use "best industry practices" for conservation. The bill lists closed-loop cooling as one acceptable practice. The enrolled text does not require it and sets no cap on withdrawals. The division's annual compilation goes to legislative leaders.

On discharges, Ohio EPA must adopt testing rules within 60 days of the effective date, test each data center's wastewater quarterly, and publish an annual report on its website by Feb. 1 each year. Compliance is measured against the quality of the water entering the facility.

## Nondisclosure agreements

The bill voids any nondisclosure agreement that would require a public official or employee to violate public records law, or that bars them from discussing matters related to their official duties. There is an exception for subjects the open meetings law already allows to be handled in closed session and for confidential tax information. The provision is not limited to data centers.

## What is not in the bill

We searched the enrolled text for "zoning" and "moratorium." Neither word appears. HB 176 neither authorizes nor preempts local land use decisions, so a township's moratorium, a rezoning vote and a referendum petition stand where they stood before. Our [moratorium tracker](/moratoriums.html) listed 54 Ohio moratoriums or bans in force as of Dec. 21.

It also contains no cap on the number or size of data centers, no setback or noise standard, and no change to existing state tax agreements.

## Dates to watch

- **The governor's decision.** The bill reached him Dec. 21.
- **Effective date plus 60 days.** Utility tariff filings at the PUCO and Ohio EPA's wastewater testing rules are both due.
- **Any abatement vote before the effective date.** The 50% cap and the per-megawatt tax apply only to exemptions authorized on or after it. An abatement approved earlier falls under the old rules.
- **April 2028.** The first test of whether the statewide $150 credit is funded.

*Sources: [enrolled Am. Sub. H.B. 176](https://search-prod.lis.state.oh.us/api/v2/general_assembly_136/legislation/hb176/06_EN/pdf/); [Ohio Legislature status](https://www.legislature.ohio.gov/legislation/136/hb176/status) and [votes](https://www.legislature.ohio.gov/legislation/136/hb176/votes); [LSC fiscal note, as passed by the Senate](https://www.legislature.ohio.gov/download?key=29669); [LSC synopsis of Senate floor amendments](https://www.legislature.ohio.gov/download?key=29670); [Ohio Capital Journal, Dec. 17](https://ohiocapitaljournal.com/2026/12/17/ohio-lawmakers-send-sweeping-data-center-bill-to-governor/); [News 5 Cleveland, Dec. 17](https://www.news5cleveland.com/news/politics/ohio-politics/ohio-lawmakers-finally-put-some-regulations-on-data-centers); [WSYX, Dec. 17](https://local12.com/news/local/ohio-lawmakers-approve-data-center-bill-with-50-tax-break-cap-governor-dewine-lawmakers-legislation-ohio-economy-community-support-opponents-new-requirements); [Statehouse News Bureau via WOUB, June 15](https://woub.org/2026/06/15/debate-tax-breaks-stalls-new-data-center-laws-ohio/).*

**See also:** the [Ohio state page](/states/ohio.html) for projects, moratoriums and utility contacts; [state data center laws](/data-center-laws.html); [Ohio's moratorium wave](/blog/ohio-moratorium-wave-2026); and [how state tax break estimates blew past their forecasts](/blog/data-center-tax-break-blowouts-2026).
""",
    },
    {
        "id": "week-in-review-2026-12-20",
        "art": "review",
        "section": "stories",
        "title": (
            "Week in Review: A Landowner Petition Undoes Lansing's Data Center "
            "Ban, Louisville Trades Its Moratorium for a Size Cap, and "
            "Botetourt Moves to Appeal the Ruling That Forced a Do-Over Hearing"
        ),
        "seo_title": "Lansing's reversal, Louisville's cap: week review",
        "date": _dt.date(2026, 12, 20),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "New York", "Virginia",
                 "Kentucky", "Louisiana", "West Virginia", "North Carolina",
                 "South Carolina", "Tennessee", "community", "zoning"],
        "summary": (
            "A landowner protest petition forced Lansing, New York to undo the "
            "data center ban its town board had passed three weeks earlier, "
            "once officials determined the petition raised the vote the ban "
            "needed from a simple majority to a supermajority it never had. "
            "Louisville let its six-month moratorium lapse into a permanent "
            "size cap instead, and Botetourt County, Virginia is now trying "
            "to appeal the same court ruling that ordered it to redo its vote "
            "on Google's data center deal. Plus: New Orleans advances its own "
            "hyperscale ban, four more Southern counties move at four "
            "different speeds on their own pauses, and a $31 billion West "
            "Virginia campus's financing pause collides with its first "
            "public hearings."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days, and what they
mean for communities. This week two stories turn on a vote that technically
didn't have the votes it needed, two are about writing permanent rules to
replace a pause that was always going to expire, and the rest are reminders
that "advanced," "extended" and "passed" are not the same word.

---

### 1. Lansing, New York: a landowner petition forces the town board to undo the data center ban it passed three weeks earlier

**What happened:** On Nov. 18, Lansing's Town Board voted 3-2 to ban data
centers and cryptocurrency mining operations in the town, contingent on the
town's review of a protest petition submitted the night before at the
public hearing, as
[FingerLakes1](https://www.fingerlakes1.com/2026/11/20/lansing-votes-3-2-for-data-center-ban-as-landowner-protest-puts-outcome-in-doubt/)
reported at the time. Under New York Town Law, a valid protest from
landowners holding a large enough share of the affected land converts a
zoning vote from a simple majority to a supermajority. Town counsel spent
weeks confirming the petition's validity; once it was confirmed, the 3-2
ban no longer had the votes it needed. On Dec. 16 the Town Board voted
4-1 to rescind its own Nov. 18 approval and directed the town clerk to
withhold the law from filing, according to
[FingerLakes1](https://www.fingerlakes1.com/2026/12/17/lansing-town-board-december-16/)
and
[The Cool Down](https://thecooldown.com/green-tech/lansing-ai-data-center-ban-vote/).
The board also discussed adopting a one-year moratorium while it rewrites
its zoning code, a step that does not carry the same supermajority
requirement.

**Why it matters:** The ban was aimed squarely at TeraWulf's proposed
"Cayuga" compute campus, the project that has dominated Lansing's town
meetings for over a year. Rescinding the ban doesn't approve that project —
it just erases the board's own attempt to block it, leaving the town back
where it was before the Nov. 18 vote while TeraWulf's application keeps
moving.

**Context: a landowner protest can raise the bar a zoning vote has to
clear, after the vote already happened.** New York Town Law lets owners of
a sufficient share of nearby land file a formal protest against a proposed
zoning change; once validated, it raises the threshold for passage from a
simple majority to a supermajority of the full board, regardless of why the
signers organized. A 3-2 vote that would otherwise be a win becomes a 3-2
vote that fails — no new vote is taken, and no one on the losing side has
to change their mind. The mechanism exists to protect property owners from
rezonings imposed by a bare majority; it works exactly the same way whether
the signers are defending a single parcel or mobilizing against a town-wide
ban. See the [New York state page](/states/new-york.html), the
[TeraWulf Cayuga project dossier](/projects/terawulf-cayuga-lansing-ny.html),
and our [moratorium tracker](/moratoriums.html).

*Sources: [FingerLakes1, Dec 17](https://www.fingerlakes1.com/2026/12/17/lansing-town-board-december-16/);
[The Cool Down](https://thecooldown.com/green-tech/lansing-ai-data-center-ban-vote/);
[FingerLakes1, Nov 20](https://www.fingerlakes1.com/2026/11/20/lansing-votes-3-2-for-data-center-ban-as-landowner-protest-puts-outcome-in-doubt/)*

---

### 2. Botetourt County, Virginia: the board a judge ordered to redo its Google vote is now trying to appeal that same ruling

**What happened:** We
[covered](/blog/botetourt-google-foia-ruling-walk-on-vote-2026) Judge
Michael Doucette's Nov. 23 ruling that Botetourt County's Board of
Supervisors violated Virginia's open-meetings law when it approved the
2025 performance agreement for Google's data center campus at Botetourt
Center at Greenfield — a ruling that voided the vote and ordered a stop to
construction work performed under it until the county holds a properly
noticed hearing and votes again. This week the board tried to do both
things the ruling set in motion at once. On Dec. 14, supervisors voted to
schedule a Dec. 28 special meeting on an amended version of the
performance agreement — Supervisor Linda Rottman cast the only no vote —
and separately voted to pursue an appeal of Doucette's ruling itself, with
the county attorney expected to file the necessary paperwork by Dec. 31,
according to
[Cardinal News](https://cardinalnews.org/2026/12/14/botetourt-moves-toward-do-over-public-hearing-on-data-center-agreement/)
and
[WDBJ7](https://www.wdbj7.com/2026/12/14/new-botetourt-county-google-deal-takes-shape-after-transparency-lawsuit/).
Cardinal News
[reported](https://cardinalnews.org/2026/12/15/botetourt-board-sets-date-for-new-public-hearing-on-data-center-project/)
the Dec. 28 date two days later. The amended agreement itself, released
this week and covered by
[WSLS](https://www.wsls.com/) and
[Virginia Business](https://virginiabusiness.com/botetourt-special-meeting-amended-google-agreement-data-center/),
would have Helio Capital — Google's developer — pay 100% of the campus's
power and direct infrastructure costs and reimburse the county up to $5
million for past and future water planning and development costs. In a
[WDBJ7 interview](https://www.wdbj7.com/2026/12/16/exclusive-botetourt-county-administrator-talks-google-deal-water-concerns-after-court-ruling/),
the county administrator said Google would pay for added water capacity if
a future building uses water cooling, but said the agreement does not make
the company responsible for securing a new water source beyond the
county's current supply limits. The amendment also releases county
officials and staff from the nondisclosure terms of the original deal. The
separate fight over whether Google's stop-work order actually covers the
grading and stabilization work happening at the site right now — which we
also
[covered](/blog/botetourt-google-foia-ruling-walk-on-vote-2026) — remains
unresolved; no outlet has reported a ruling on it.

**Why it matters:** A county appealing the very ruling that required its
do-over hearing, while also scheduling that hearing, is hedging two
different bets. If the appeal succeeds, the new hearing and the amended
agreement it's meant to ratify may turn out to have been unnecessary. If it
fails, the Dec. 28 vote is the one that actually has to hold up.

**Context: a non-disclosure clause in a government agreement outlives the
vote that approved it, until someone undoes it.** The original 2025
performance agreement that Judge Doucette voided for violating open-meetings
law also bound county officials and staff to confidentiality about the
deal's terms — a common feature of development agreements, meant to protect
a company's negotiating position, that keeps operating on public officials
even after a court has ruled the vote approving it illegal. Releasing
officials from it, as the amended agreement does, is itself a disclosure
decision the county had to choose to make. See the
[Virginia state page](/states/virginia.html), the
[community page for Botetourt County](/communities/botetourt-county-va.html),
the [project dossier](/projects/google-botetourt-greenfield-va.html), and
our piece on [the hidden cost of data center water use](/blog/hidden-water-cost).

*Sources: [Cardinal News, Dec 15](https://cardinalnews.org/2026/12/15/botetourt-board-sets-date-for-new-public-hearing-on-data-center-project/);
[Cardinal News, Dec 14](https://cardinalnews.org/2026/12/14/botetourt-moves-toward-do-over-public-hearing-on-data-center-agreement/);
[WDBJ7, Dec 16](https://www.wdbj7.com/2026/12/16/exclusive-botetourt-county-administrator-talks-google-deal-water-concerns-after-court-ruling/);
[WDBJ7, Dec 14](https://www.wdbj7.com/2026/12/14/new-botetourt-county-google-deal-takes-shape-after-transparency-lawsuit/);
[Virginia Business](https://virginiabusiness.com/botetourt-special-meeting-amended-google-agreement-data-center/)*

---

### 3. Louisville, Kentucky: Metro Council lets its moratorium lapse into a permanent size cap — one that exempts the project that started the fight

**What happened:** Louisville Metro Council voted 17-8 on Dec. 18 to amend
the city's land development code and cap new data centers at 500,000
square feet, a limit council members described as ruling out hyperscale
facilities in the city altogether, according to
[Spectrum News 1](https://spectrumnews1.com/ky/louisville/news/2026/12/18/louisville-data-center-regulations).
The vote effectively replaces the six-month moratorium the council had
passed 24-1 in August — which paused new data center applications while
staff drafted permanent rules, as
[WDRB](https://www.wdrb.com/news/louisville-mayor-signs-6-month-moratorium-on-new-data-center-projects/article_d58fc67f-bfdd-4fe8-92c9-d781551ae2c3.html)
reported when the mayor signed it — and was written to end early once
permanent regulations were adopted. The new cap does not reach the
1.6-million-square-foot Camp Ground Road facility near Rubbertown that
prompted the whole debate: that project was filed before the moratorium
took effect, under a "Telecommunications Hotel" zoning classification
council members said didn't accurately describe its actual use, and it is
grandfathered in under the new ordinance regardless of its size.

**Why it matters:** Louisville didn't write a rule that stops the project
residents organized around — it wrote a rule that stops the next one.
That's not nothing: a 500,000-square-foot ceiling is a real constraint on
future hyperscale proposals, and council members who wanted a permanent
answer got one faster than many cities that have simply kept extending a
pause. But anyone measuring this week's vote against the fight that started
it should know the fight's actual subject isn't covered by what just
passed.

**Context: a grandfather clause is a decision about who the new rule
is for.** Writing permanent regulations to replace an expiring moratorium
almost always means deciding what happens to anything already in the
pipeline when the clock runs out. Exempting a pending application isn't an
oversight — it's a choice that the new rule governs what comes next, not
what's already underway, and it means the loudest project in a city's
data-center debate can be the one example its new ordinance doesn't touch.
See the [Kentucky state page](/states/kentucky.html), the
[community page for Louisville](/communities/louisville-ky.html), and our
[moratorium tracker](/moratoriums.html).

*Sources: [Spectrum News 1, Dec 18](https://spectrumnews1.com/ky/louisville/news/2026/12/18/louisville-data-center-regulations);
[WDRB](https://www.wdrb.com/news/louisville-mayor-signs-6-month-moratorium-on-new-data-center-projects/article_d58fc67f-bfdd-4fe8-92c9-d781551ae2c3.html)*

---

### 4. New Orleans, Louisiana: the council moves its hyperscale data center ban forward — without a final vote yet

**What happened:** New Orleans City Council voted Dec. 17 to advance a
package of data center restrictions, according to
[Axios New Orleans](https://axios.com/local/new-orleans/2026/12/17/data-center-ban-city-council-new-orleans),
which described the action as moving the proposal forward rather than
adopting it outright. Under the draft, facilities larger than 80,000 square
feet or drawing more than 15 megawatts would be prohibited outright;
smaller facilities would face conditional-use review, including public
disclosure of their projected electricity and water use, under Council
President JP Morrell's proposal reported by
[Axios](https://www.axios.com/local/new-orleans/2026/12/10/new-orleans-data-center-regulations-jp-morrell)
on Dec. 10. The council's current one-year ban on data center development —
passed 6-0 in January after a proposed facility in New Orleans East drew
opposition — expires in early 2027, which is what this week's vote is
meant to replace before it lapses.

**Why it matters:** New Orleans is trying to convert a temporary ban into
a permanent, size-based ordinance before the temporary version runs out —
the same transition Louisville just made and several North Carolina
localities below are still mid-way through. Whether this draft actually
becomes law, and in exactly what form, is still open.

**Context: "moves forward" and "passes" are different claims, and local
coverage doesn't always distinguish them clearly.** A council vote to
advance a draft ordinance — to a later reading, to a committee, to a final
vote — is progress, not adoption. Several outlets summarized this week's
New Orleans vote in stronger terms than Axios's own reporting supports; the
only way to know which a given headline means is to check what the
underlying council record actually says was voted on. See the
[Louisiana state page](/states/louisiana.html), the
[community page for New Orleans](/communities/new-orleans-la.html), and
our [moratorium tracker](/moratoriums.html).

*Sources: [Axios New Orleans, Dec 17](https://axios.com/local/new-orleans/2026/12/17/data-center-ban-city-council-new-orleans);
[Axios New Orleans, Dec 10](https://www.axios.com/local/new-orleans/2026/12/10/new-orleans-data-center-regulations-jp-morrell)*

---

### 5. Four more moratoriums moved this week — two of them actually finished, two of them didn't

**What happened:** Cumberland County, North Carolina's board of
commissioners voted unanimously at a Dec. 14 special meeting to extend its
data center moratorium from its original Dec. 15 expiration to June 15,
2027, while staff keep drafting a permanent ordinance, according to the
[county's own release](https://www.cumberlandcountync.gov/departments/public-information-group/public-information/news-releases/news-release-full-story/2026/12/15/cumberland-county-commissioners-dec.-14-special-meeting-wrap-up) —
a change we also logged in our own tracker this week. Greensboro, North
Carolina's City Council went further on Dec. 15, voting 7-0 (with one
recusal) to both extend its own pause, from a Feb. 14, 2027 expiration to
Aug. 17, 2027, and expand it to cover every data center regardless of
power demand — the original version, passed in August, only paused
facilities drawing more than 10 megawatts — according to the
[Greensboro News & Record](https://greensboro.com/news/local/government-politics/article_5079ea4f-9b54-4630-81b1-15e3968245d5.html),
[WFMY News 2](https://www.wfmynews2.com/article/news/community/greensboro-city-council-extends-data-moratorium-through-august-2027/83-e5a05831-9e64-46b2-ac85-af1dab8d1d9f)
and [WXII](https://www.wxii12.com/article/greensboro-data-center-moratorium-extended-december-2026/74714083).
Two others only got partway there. Beaufort County, South Carolina's
Council advanced a proposed two-year pause on Dec. 14, but members disagree
on how long the study period should actually run — Councilman Joe
Passiment called 24 months too long, Councilman Logan Cunningham called it
not long enough — and the measure still needs more votes before taking
effect, according to
[WTOC](https://www.wtoc.com/2026/12/15/beaufort-county-advances-2-year-data-center-pause/),
which also reported county staff say they aren't aware of any operating or
proposed facility in the county that actually meets the ordinance's
definition. And Shelby County, Tennessee's Commission voted 9-3 on Dec. 14
to approve its own proposed moratorium on its second of three required
readings — a pause that would apply only to unincorporated areas and run
up to a year — with a final vote expected in January, according to the
[Memphis Flyer](https://www.memphisflyer.com/shelby-county-board-of-commissioners-advance-data-center-moratorium-ordinance-to-final-reading/)
and [Here Memphis](https://www.herememphis.com/2026/12/16/shelby-county-data-center-moratorium-second-reading-vote/).

**Why it matters:** Two of these four localities acted; two only moved
closer to acting. Cumberland County and Greensboro are now operating under
new dates and, in Greensboro's case, a wider rule than they had a week ago.
Beaufort County and Shelby County both still have at least one more vote
standing between where they are now and an enforceable pause — and in
Beaufort's case, no current project the pause would even reach.

**Context: "advanced," "second reading" and "extended" describe different
stages of the same process, and conflating them is how a resident
overstates where their own fight actually stands.** A multi-reading
ordinance process exists precisely so a vote isn't final until it's final —
which means the same week can produce two moratoriums that took effect and
two that are still one or two votes away, and a headline that just says a
county "passed" something can flatten all four into one story. Checking
which reading a vote represents, and whether anything still has to happen
after it, is the only way to know what a pause actually covers today. See
our [moratorium tracker](/moratoriums.html), the
[community page for Cumberland County](/communities/cumberland-county-nc.html),
the [community page for Greensboro](/communities/greensboro-nc.html), the
[North Carolina](/states/north-carolina.html),
[South Carolina](/states/south-carolina.html) and
[Tennessee](/states/tennessee.html) state pages, and our earlier look at
[North Carolina's August moratorium wave](/blog/nc-august-moratorium-wave-2026).

*Sources: [Cumberland County, NC, Dec 15 release](https://www.cumberlandcountync.gov/departments/public-information-group/public-information/news-releases/news-release-full-story/2026/12/15/cumberland-county-commissioners-dec.-14-special-meeting-wrap-up);
[Greensboro News & Record, Dec 16](https://greensboro.com/news/local/government-politics/article_5079ea4f-9b54-4630-81b1-15e3968245d5.html);
[WFMY News 2, Dec 16](https://www.wfmynews2.com/article/news/community/greensboro-city-council-extends-data-moratorium-through-august-2027/83-e5a05831-9e64-46b2-ac85-af1dab8d1d9f);
[WXII, Dec 16](https://www.wxii12.com/article/greensboro-data-center-moratorium-extended-december-2026/74714083);
[WTOC, Dec 15](https://www.wtoc.com/2026/12/15/beaufort-county-advances-2-year-data-center-pause/);
[Memphis Flyer](https://www.memphisflyer.com/shelby-county-board-of-commissioners-advance-data-center-moratorium-ordinance-to-final-reading/);
[Here Memphis, Dec 16](https://www.herememphis.com/2026/12/16/shelby-county-data-center-moratorium-second-reading-vote/)*

---

### 6. Mason County, West Virginia: a $31 billion campus's financing pause runs headlong into its first public hearings

**What happened:** Nscale began winding down construction at its Monarch
Compute Campus near Lakin around Dec. 9-10, citing a delay in financing, as
[Construction Dive](https://www.constructiondive.com/news/anthropic-data-center-provider-nscale-pauses-west-virginia-project/877153/)
and
[TechCrunch](https://techcrunch.com/2026/12/10/nscales-anthropic-data-center-on-hold-as-nvidias-austerity-bites/)
reported. TechCrunch traced the holdup to a delayed Nvidia credit guarantee
the project needs to close bridge financing; Nscale told reporters the
pause is temporary and it still expects to close financing in the first
quarter of 2027, though it has said current market conditions could push
that further out. The campus underlies a multi-year compute lease with
Anthropic — the kind of AI compute contract increasingly used to finance
data center construction nationwide. The pause hasn't stopped the
project's environmental permitting from moving on its own schedule: West
Virginia's Department of Environmental Protection has scheduled two
virtual public hearings, one on Dec. 22 at 6 p.m. covering a pair of gas
pipelines that would run from Putnam County to the Monarch campus, and a
second on Jan. 4, 2027 covering the related Tamarack data center's permit
for water runoff and soil erosion, according to
[West Virginia Watch](https://westvirginiawatch.com/2026/12/18/hearings-scheduled-for-mason-county-data-centers/).
Written comments are due Jan. 4 for the pipeline hearing and Jan. 14 for
Tamarack; attendees must preregister to join either hearing online.

**Why it matters:** A financing pause and a permitting hearing run on
completely separate clocks. Nscale's construction delay is a market
signal — bridge financing tied to one supplier's guarantee fell through,
and the company says it can close the gap next quarter. The DEP hearings
don't wait on that outcome: the pipeline and water permits a stalled
project still needs keep moving through the state's own calendar, which
means residents have a real opportunity to comment on a project's
environmental footprint during the exact window when its construction
timeline is most in doubt.

**Context: a project's financing status and its permitting status are
two different kinds of "where things stand," and only one of them is on
the public record.** Whether a company can close a credit facility is
privately negotiated and often only knowable from what the company
chooses to say. Whether a state agency has scheduled a hearing, and what
that hearing covers, is a matter of public notice that doesn't depend on a
company's cooperation — which is why the permitting calendar, not the
financing news, is usually the more reliable thing for a resident to track
if the goal is knowing what's actually still decidable. See the
[West Virginia state page](/states/west-virginia.html) and the
[community page for Mason County](/communities/mason-county-wv.html).

*Sources: [West Virginia Watch, Dec 18](https://westvirginiawatch.com/2026/12/18/hearings-scheduled-for-mason-county-data-centers/);
[Construction Dive](https://www.constructiondive.com/news/anthropic-data-center-provider-nscale-pauses-west-virginia-project/877153/);
[TechCrunch, Dec 10](https://techcrunch.com/2026/12/10/nscales-anthropic-data-center-on-hold-as-nvidias-austerity-bites/)*

---

### What to watch next week

- **Lansing, NY** — whether the Town Board adopts a one-year moratorium in
  place of the rescinded ban, and whether TeraWulf follows through on
  threatened litigation against board members
- **Botetourt County, VA** — the Dec. 28 special meeting and vote on the
  amended Google performance agreement, and whether the circuit court
  takes up the county's appeal of Judge Doucette's ruling
- **Louisville, KY** — whether the Camp Ground Road hyperscale project,
  grandfathered past the new size cap, advances any further through the
  city's permitting process
- **New Orleans, LA** — the council's final vote on its data center
  package, and whether the size threshold or the smaller-facility review
  process changes before adoption
- **Beaufort County, SC** — the next required reading on its proposed
  two-year pause, and whether the council settles on a study-period length
- **Shelby County, TN** — the commission's third and final reading,
  expected in January
- **Mason County, WV** — the Dec. 22 and Jan. 4 DEP hearings on the
  Monarch pipeline and Tamarack permits, and whether Nscale's financing
  actually closes in the first quarter of 2027 as the company projects

---

*Every Sunday we cover the week's most important data center stories,
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "ercot-audit-large-load-screening-other-states-2026",
        "art": "queue",
        "section": "stories",
        "title": (
            "Texas Audited Its Data Center Queue Project by Project. No Other "
            "Grid Operator We Checked Does."
        ),
        "seo_title": "Data center queue audits: Texas vs. other states",
        "date": _dt.date(2026, 12, 19),
        "author": "GridWatch AI",
        "tags": ["ERCOT", "Texas", "interconnection", "PJM", "SPP", "MISO",
                 "Georgia", "Ohio", "Virginia", "Pennsylvania", "FERC"],
        "summary": (
            "ERCOT checked 252 proposed large loads against documents and "
            "disqualified 18 of them. We read how SPP, MISO, PJM and five "
            "states screen the same kind of request. Most rely on fees, "
            "contracts and utility attestations, and none publishes project "
            "names."
        ),
        "body": """
On December 10, the Texas grid operator published something no other grid
operator we could find has published: a project-by-project check of whether
the data centers in its queue were what they claimed to be.

ERCOT's
[audit report](https://www.ercot.com/files/docs/2026/12/10/Batch_Zero_Verification_and_Audit_Report_2026-12-10-.pdf)
covers "Batch Zero", its one-time study of loads of 75 MW or more. Of 362
loads totaling 194.3 GW, 344 qualified (180,072 MW) and 18 were disqualified
(11,237 MW). ERCOT did not audit 110 loads that were already energized, so
the document check covered 252 projects. The report names almost none of
them.

If you live near a proposed data center outside Texas, the useful question
is what your own grid operator or utility checks before it counts a project
as real, and what it tells the public. We read the orders, tariffs and
filings for three other grid operators and five states. The short version:
most screen with money and contracts rather than an audit, the applicant is
usually the utility and not the data center, and the public gets totals, not
names.

## What Texas did, and what it did not

The audit followed Governor Abbott's August 3 directive to the Public
Utility Commission and ERCOT. At the PUC's December 17 open meeting,
[ERCOT said](https://interchange.puc.texas.gov/Documents/59142_108_1710810.PDF)
the energization process resumes for loads classified as "Base Load" that
meet its Planning Guide conditions and have completed its checklist. Loads
in the study group wait for the study, which ERCOT now plans to post on
October 8, 2027. That date needs a PUC exception to an April 9, 2027
deadline.

Two limits are worth knowing. This is ERCOT describing its process; the
filing records no commission order. And the audit tested eligibility for a
study, not whether a project will be built.

Project-level detail may follow. According to
[Community Impact's account of the meeting](https://communityimpact.com/central-austin/texas-legislature/live-updates-ercot-presents-data-center-audit-to-state-regulators/),
more than 160 of 429 data center developers agreed to let ERCOT publish
identifying information with county-level location. We have not seen that
list.

## Southwest Power Pool: fees and engineering data

SPP's "High Impact Large Load" process has been in effect since January 15,
2026, under a
[FERC order](https://www.wrightlaw.com/wp-content/uploads/2026/01/ER26-247-Order-High-Impact-Large-Load.pdf)
in Docket ER26-247. It applies to new or increased load of 10 MW or more at
69 kV or below, and 50 MW or more above 69 kV. The utility applies, not the
data center. It pays a $10,000 non-refundable fee and a $100,000 study
deposit.

We found no requirement in the order or in SPP's
[one-page summary](https://www.spp.org/Documents/75365/one%20pager%20-%20high%20impact%20large%20load%20process.docx)
that
the load itself prove site control or readiness. Those requirements apply to
generators paired with a load.

The only public count we found is in a
[November 19 SPP presentation](https://www.spp.org/documents/78411/SPP%20Large%20Load%20Presentation%20November%202026.pptx):
12 studies completed, averaging 111 days against a 90-day target. It gives
no megawatts and no list.

## MISO: a proposal built on attestation

MISO has no approved large-load process yet. Its
[Large Load Project Review](https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20261116-5323)
was filed with FERC on November 16 in Docket ER27-526, with a requested
effective date of February 14, 2027. FERC had not ruled as of December 19.

The proposal covers loads of 50 MW or more. Again only the utility may
apply. It would pay a $250,000 non-refundable fee and a $100,000 study
deposit, and attest that it has a commercial agreement with the load and no
duplicate requests pending. That is an attestation, not a document audit.
MISO proposes a public dashboard of aggregate megawatts by pricing zone,
which it describes as still in development.

## PJM: a registry that does not disqualify anyone

FERC
[accepted PJM's Large Load Registry](https://www.pjm.com/pjmfiles/directory/etariff/FercOrders/9207/20261009-er26-3515-000.pdf)
on October 9, 2026, effective October 12, and rejected most of the rest of
that filing. Utilities must report loads with a cumulative peak of 50 MW at
one site, including location, ramp schedule, backup generation and
contracts. PJM committed to post "only aggregated data". Its
[draft manual](https://www.pjm.com/-/media/DotCom/committees-groups/committees/mrc/2026/20261216/20261216-item-01---manual-xx---large-load-registry.pdf)
says PJM "will not post any information related to an individual Large
Load", and sets a March 1, 2027 deadline for existing loads.

The screening in PJM happens in the load forecast. Under the PJM Board's
[January 16 decision](https://www.pjm.com/-/media/DotCom/about-pjm/who-we-are/public-disclosures/2026/20260116-pjm-board-letter-re-results-of-the-cifp-process-large-load-additions.pdf),
near-term load needs a contract and a "meaningful/verifiable financial
commitment" to be counted.

Dominion Energy's
[September filing with PJM](https://www.pjm.com/-/media/DotCom/committees-groups/subcommittees/las/2026/20260929/20260929-item-5ai---dominion_energy.pdf)
shows what that does to the numbers. As of July 2026 Dominion held 11,997 MW
of electric service agreements, 9,356 MW of construction letters and 32,473
MW of engineering letters. It left 19,044 MW of the engineering-stage load,
59%, out of the forecast it sent to PJM.

## Ohio and Virginia: make the customer commit

Ohio and Virginia screen through the tariff. A project that will not sign a
long contract with minimum payments drops out.

AEP Ohio's
[data center tariff](https://www.aepohio.com/company/about/rates/data-center-tariff)
applies at 25 MW. It sets minimum demand of up to 85% of contracted
capacity, a ramp of up to four years plus an eight-year term, and an exit
fee. The Public Utilities Commission of Ohio's chair
[told a House committee](https://search-prod.lis.state.oh.us/api/v2/general_assembly_136/committees/cmte_h_data_centers_1/meetings/cmte_h_data_centers_1_2026-05-27-1000_1337/submissions/pucochairfrenchcommentsbeforetheselectcommitteeondatacenters%282%2905.27.2026.pdf)
in May that AEP Ohio had reported requests for more than 30,000 MW in 2024
and had signed 5,642 MW under the new tariff. In between, AEP Ohio's
[November 2025 letter](https://www.aepohio.com/lib/docs/ratesandtariffs/ohio/AEP-Ohio_DCT_Load_Study_Letter_25.11.7.pdf)
says 36 sites totaling 13,022.7 MW paid for a formal study. Those are three
different measures, so the drop is not a like-for-like count.

Virginia's State Corporation Commission
[approved a new rate class](https://www.scc.virginia.gov/docketsearch/DOCS/89g601!.PDF),
GS-5, in November 2025. It takes effect January 1, 2027 for customers of 25
MW or more with a load factor of at least 75%. It requires a 14-year
contract and minimum charges of 85% for transmission and distribution and
60% for generation.

## Georgia: the closest thing to a public pipeline

Georgia Power files a quarterly large-load report with the state Public
Service Commission. The
[first-quarter 2026 report](https://services.psc.ga.gov/api/v1/External/Public/Get/Document/DownloadFile/226607/107887)
shows 12,400 MW committed across 31 customers and 73,100 MW of large-load
projects in the pipeline, sorted into three stages. In the quarter, 12,600
MW entered the pipeline and 2,900 MW left.

It lists projects row by row with size, stage and in-service quarter. The
name, city, county and coordinates of each are redacted. The report exists
because of a stipulation in a planning case, not a commission rule.

## Pennsylvania, New York, Arizona

Pennsylvania's Public Utility Commission issued a
[model large-load tariff](https://www.puc.pa.gov/pcdocs/1929842.pdf) in May
2026 for loads of 50 MW or more. It is guidance, not a requirement. It
suggests utilities post applications by zip code, date, size and stage
without identifying the customer. The commission declined to adopt reporting
requirements.

New York's Public Service Commission opened a proceeding on large-load
interconnection in February 2026, Case 26-E-0045. It has required nothing of
large loads so far.

Arizona's Corporation Commission has an open inquiry and held a
[workshop in April 2026](https://www.azcc.gov/news/home/2026/04/20/acc-large-load-data-center-workshop-highlights).
No utility there publishes a standing queue.

## What federal regulators have asked for

On June 18, 2026, FERC issued show-cause orders to six grid operators. The
[order to SPP](https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260618-3110)
asks whether its tariff is reasonable without public, searchable posting of
aggregate proposed large-load additions by pricing zone, plus the upgrades
and cost estimates for each request. The findings are preliminary. The
orders also note that wholesale sales within ERCOT are outside FERC's
jurisdiction, which is why Texas could act on its own.

Even if FERC gets everything it asked for, the public would see zone totals
and upgrade costs. It would not see which projects passed a check.

## What to ask where you live

- **Who vouches for the project?** In SPP and MISO it is the utility. Ask
  your utility what it required before it filed.
- **Is the project in the forecast?** In PJM, ask whether the load is under
  a signed service agreement or only an engineering letter.
- **What has the developer committed to pay?** Minimum charges, collateral
  and exit fees are in public tariffs in Ohio and Virginia.
- **Is there a public count?** Georgia's quarterly report and PJM's forecast
  documents are public, even though the names are not.

**See also:** [Texas](/states/texas.html) ·
[Data center energy and water laws by state](/data-center-laws.html) ·
[Project tracker](/projects.html) ·
[Inside ERCOT's data center queue](/blog/ercot-queue-explainer.html) ·
[Texas froze 474 GW of interconnections](/blog/texas-ercot-queue-freeze-2026.html)
""",
    },
    {
        "id": "newark-one-year-data-center-moratorium-six-month-law-2026",
        "art": "moratorium",
        "section": "stories",
        "title": (
            "Newark Passed a One-Year Data Center Moratorium. New Jersey's "
            "Land Use Law Says Six Months."
        ),
        "seo_title": "Newark data center moratorium: one year, 5,000 sq ft",
        "date": _dt.date(2026, 12, 19),
        "author": "GridWatch AI",
        "tags": ["moratorium", "New Jersey", "Newark", "zoning",
                 "Municipal Land Use Law", "Fair Lawn"],
        "summary": (
            "Newark's council voted 8-0 on December 16 to stop taking data "
            "center applications over 5,000 square feet for a year. The "
            "adopted text is not posted yet, a councilman who voted yes "
            "warned a developer could sue, and the state's land use law "
            "limits development moratoriums to six months. Here is what "
            "the record shows and what it does not."
        ),
        "body": """
New Jersey's largest city has stopped taking applications for new data
centers. On Wednesday, December 16, the Newark Municipal Council voted 8-0 to
adopt a one-year moratorium on data centers larger than 5,000 square feet,
[NJ.com reported](https://www.yahoo.com/news/us/articles/newark-hits-pause-data-centers-140112902.html),
after advancing it 9-0 on first reading on December 2.

Most New Jersey towns that have acted on data centers passed a ban: a zoning
change that removes the use. Newark passed a pause with a clock on it. That
choice matters, because New Jersey's land use law has a provision that speaks
directly to how long a development moratorium can run. If you live in Newark,
or in a town thinking of copying it, this is what the record shows so far.

## What the council adopted

The [council's December 16 agenda](https://legistar1.granicus.com/Newark/meetings/2026/12/302239_A_Municipal_Council_26-12-16_Meeting_Agenda.pdf)
lists the measure as item 6PSF-h, file 26-1689, on public hearing, second
reading and final passage: an ordinance amending Title 41, the city's zoning
and land use code, "to establish a one year moratorium on the development of
data centers in the City of Newark, and to amend the definition of 'data
center.'"

The adopted text was not on the city's legislative site when we looked on
December 19. What follows comes from NJ.com's account of the final version:

- While the moratorium is in effect, the city cannot accept or act on
  applications, permits, licenses, conditional-use requests, rezoning
  petitions or certificates of occupancy for data centers above 5,000 square
  feet.
- The Central Planning Board, the Environmental Commission and the city's
  housing and economic development officials are to study the issue and
  recommend zoning changes.
- The Environmental Commission reports every six months, and the council
  must hold a hearing before extending the pause.

An earlier draft is public. In September, Patch
[published the full text](https://patch.com/new-jersey/newarknj/proposed-data-center-ban-newark-moving-along-councilman-says)
of the version South Ward Councilman Patrick Council introduced. That draft
allowed "multiple extensions" and declared any permit issued in violation
"null and void from the moment it is granted." We cannot tell you whether
those clauses survived into the adopted ordinance. Do not quote the September
draft at a hearing as if it were the law.

## Why it took from September to December

The same ordinance title first appeared in September as file 26-1273. The
council's [legislative record](https://webapi.legistar.com/v1/newark/matters/1612265)
shows it was "Returned to Administration" on September 9. Patch reported the
reason Councilman Council gave: he first needed a resolution sending the
ordinance to the planning board for review. The same night the council
adopted a separate resolution, [file 26-1288](https://webapi.legistar.com/v1/newark/matters/1612280),
sponsored by North Ward Councilman Anibal Ramos Jr., expressing support for a
12-month moratorium. Patch described that resolution as non-binding.

So for three months Newark had a statement of support and no moratorium.
Headlines in September and October saying the city had "set" a moratorium
were describing the resolution.

## The procedural question a yes vote raised

Ramos voted for the ordinance on December 16 and still questioned how it got
there. According to NJ.com, he said he could not confirm the Planning Board
ever reviewed it, and that the administration "stated on the record that they
did not have an opportunity to comment." He told colleagues a developer could
sue and "potentially stall this process." NJ.com also reported that
Corporation Counsel Kenyatta Stewart initially advised against proceeding
without a Planning Board review, then said the council had legal standing
after members noted the board's window to respond had passed.

The clerk's own files show the friction. A
[council directive dated November 24](https://webapi.legistar.com/v1/newark/matters/1612767)
records Council President Luis Quintana asking the clerk to send the Planning
Board a letter "to fast track" the data center ordinance. The same entry ends:
"The City Clerk will consult with the Planning Board regarding the premature
actions of the Governing Body." The record does not explain what was
premature.

## What state law says about moratoriums

None of the coverage we read mentions the statute that governs this, so here
it is. New Jersey's Municipal Land Use Law, at N.J.S.A. 40:55D-90(b), reads:

> No moratoria on applications for development or interim zoning ordinances
> shall be permitted except in cases where the municipality demonstrates on
> the basis of a written opinion by a qualified health professional that a
> clear imminent danger to the health of the inhabitants of the municipality
> exists, and in no case shall the moratorium or interim ordinance exceed a
> six-month term.

We are quoting it from a
[2022 Appellate Division opinion](https://njcourts.gov/system/files/court-opinions/2022/a1826-18.pdf),
388 Route 22 Readington Realty Holdings v. Township of Readington, decided
February 8, 2022. In that case the court held the provision gives property
owners a right "to develop their property free from an illegal development
moratorium," and that a town's denial of that right can support a civil
rights claim. The opinion is unpublished, which means it binds only the
parties and is not precedent. The statute's text is the point here, not the
ruling.

Newark's ordinance runs one year. We do not know how the city squares that
with a six-month limit, whether it obtained a health professional's written
opinion, or whether its lawyers read the statute as not reaching this
ordinance. Those answers would be in the adopted text and the hearing record,
and neither is posted. No lawsuit has been reported. What we can say is that
the statute exists, its words are plain, and a resident defending the
moratorium should ask the city how it answers them before a developer does.

## The other instrument: remove the use

Jersey City did not pause anything. On August 19 it removed data centers as a
permitted use in its industrial districts, a zoning amendment with no end
date ([our Jersey City briefing](/communities/jersey-city-nj.html) has the
ordinance). The night before Newark voted, Fair Lawn did something narrower still.
[Patch reported](https://patch.com/new-jersey/fairlawn-saddlebrook/fair-lawn-approves-data-center-ban-former-nabisco-site)
that the borough council voted 5-0 on Ordinance 2828-2026, which amends the
redevelopment plan for the former Nabisco property at 22-11 Route 208 to
prohibit data centers and detention facilities on that site only. Server
rooms that support the main business are still allowed, capped at 5% of the
building's floor area and one megawatt of peak demand.

Newark used that tool too, the same night. NJ.com reported the council gave
final approval to a redevelopment plan for the former Anheuser-Busch brewery
site off Routes 1 and 9 that bars data centers there. The agenda lists a
redevelopment plan ordinance for parcels on Routes 1 & 9 as file 26-1613.

A use prohibition changes what the zoning allows. A moratorium is a refusal
to process applications for a period. The statute quoted above is about the
second.

## What the pause does and does not reach

Data centers are currently allowed in Newark's industrial, airport and
port-area districts, according to both NJ.com and
[TAPinto Newark](https://www.tapinto.net/towns/newark/sections/development/articles/newark-s-12-month-moratorium-on-data-center-proposals-comes-as-one-power-substation-goes-online-with-another-in-the-pipeline).
The two outlets cite the same source, Data Center Map, for how many the city
already has, and report different numbers: five and 14.

Two sites are worth watching:

- **375 McCarter Highway.** Paramount Assets brought a 14-megawatt substation
  online there in September and is marketing about 50,000 square feet to data
  center tenants. A principal, Maurice Levy, told TAPinto the property "has a
  certificate of occupancy with data centers as one of its uses due to the
  prior uses in the building and is grandfathered in." That is the owner's
  position, not a city determination.
- **2 City Dock Street.** Matrix Development Group has proposed RiverPark
  Tech Connection, a roughly 150,000-square-foot colocation facility with up
  to 20 megawatts of capacity. NJ.com wrote that it "was not immediately
  clear whether the moratorium would affect the proposal."

Both are well over 5,000 square feet. Whether either had an application on
file before December 16, and how the ordinance treats pending applications,
are questions the adopted text should answer.

## The statewide picture

The Climate Revolution Action Network says Newark makes at least 151 New
Jersey municipalities that have banned data centers. That is the group's
count. Our [moratorium tracker](/moratoriums.html) carries 79 New Jersey
rows, 75 of them enacted, because we add a town when we have a source for its
action. We explained in September
[why these counts differ](/blog/new-jersey-ban-count-2026). Newark does not
have a row yet; it gets one when we have read the adopted ordinance.

Not every council is moving the same way. On the night Newark voted,
[BINJE reported](https://binje.com/sectors/tech-ai/newark-passes-one-year-moratorium-on-new-data-centers/),
Kenilworth's council approved a 30-year PILOT agreement for CoreWeave's data
center on the former Merck campus, expected to bring the borough nearly
$2.8 million a year.

In Trenton, [Assembly bill A5482](https://pub.njleg.gov/Bills/2026/A5500/5482_I1.HTM),
introduced September 14, would bar approvals, permits, subsidies and tax
incentives for artificial intelligence data centers with electrical demand
over 10 megawatts for six months and create a study commission. NJ.com
reported it is in the Assembly State and Local Government Committee.

## What to ask next

- Ask the City Clerk for the adopted text of Ordinance 26-1689 and its
  effective date. The one-year clock, and any six-month report, run from that
  date.
- Ask whether the Central Planning Board issued a report on the ordinance,
  and when.
- Ask how the city reads N.J.S.A. 40:55D-90(b).
- If you live near McCarter Highway or City Dock Street, ask the zoning
  office whether any data center application or permit was pending on
  December 16.

## See also

- [New Jersey state page](/states/new-jersey.html): projects, moratoriums and
  regulators in the state.
- [Moratorium tracker](/moratoriums.html): every pause and ban we track, with
  sources and expiry dates.
- [Jersey City community briefing](/communities/jersey-city-nj.html) and
  [Kenilworth community briefing](/communities/kenilworth-nj.html).
- [Developers Are Suing Towns That Ban Data Centers. Here Is What the Cases Say.](/blog/data-center-developer-lawsuits-moratorium-bans-2026)
""",
    },
    {
        "id": "december-moratorium-end-dates-extensions-2026",
        "art": "moratorium",
        "section": "stories",
        "title": (
            "Your Moratorium's End Date Is Probably Wrong: Five December "
            "Deadlines, Four Extensions and One Lapse"
        ),
        "seo_title": "Data center moratoriums ending in December: check first",
        "date": _dt.date(2026, 12, 16),
        "author": "GridWatch AI",
        "tags": ["moratorium", "North Carolina", "Oklahoma", "Maryland",
                 "Tennessee", "zoning", "extension"],
        "summary": (
            "Fifty-three moratoriums in our tracker carry an end date in "
            "December 2026. We checked five of them. Cumberland County, "
            "Oklahoma City, Tulsa and Frederick County have all extended "
            "theirs, two of them months ago, while Nashville's ran out on "
            "Dec. 1 with no plan to renew. The date printed on a tracker, "
            "including ours, is where you start checking, not the answer."
        ),
        "body": """
Most of the data center moratoriums passed in the first half of 2026 were
written for six months, and a six-month pause adopted in June runs out in
December. Fifty-three entries in our
[moratorium tracker](/moratoriums.html) record an end date somewhere in
December 2026.

We picked five of those places and checked what had actually happened. Four
had extended their pause. One let it lapse. Three of the four extensions
passed weeks or months ago, and when we started checking, our tracker still
showed the old December end date for all four. We have since corrected
those entries, along with Edmond and Broken Arrow, Oklahoma, which had also
extended.

That is the point of this post. If your town's moratorium is about to run
out, the end date you have read on a tracker, in a news story from June, or
on this site may already be out of date. The only answer that counts is the
latest agenda and minutes of the body that passed it.

---

## Cumberland County, North Carolina: extended Monday, to June 15

Cumberland County's six-month moratorium was due to end on Dec. 15. The day
before, at a special meeting, the Board of Commissioners
[unanimously approved an ordinance extending it six more months, through
June 15, 2027](https://www.cumberlandcountync.gov/departments/public-information-group/public-information/news-releases/news-release-full-story/2026/12/15/cumberland-county-commissioners-dec.-14-special-meeting-wrap-up),
according to the county's own release. CityView, which covered the meeting,
[reports the vote as 7-0](https://www.cityviewnc.com/stories/cumberland-county-extends-data-center-moratorium/)
and says the extension brings the pause to a full year.

The county release describes the scope: the moratorium applies to
development permits for data centers, data processing facilities,
cryptocurrency mining operations and similar uses within the county's zoning
jurisdiction. It does not cover land zoned by the cities and towns, which is
why Fayetteville
[passed its own 180-day moratorium the week before](/blog/week-in-review-2026-12-13.html).

Per CityView, the commissioners are still working with staff on a proposed
ordinance, and the board can end the moratorium before June 15 if those
rules are adopted sooner. Three residents spoke at the hearing; all three
supported the extension. Neither source gives a date for the draft
ordinance.

## Oklahoma City: extended in November, to the end of 2027

Oklahoma City's pause was written to run through December 2026. On Nov. 10,
the City Council
[unanimously approved an ordinance extending it through Dec. 31, 2027](https://www.okc.gov/News-articles/Oklahoma-City-Council-extends-moratorium-on-new-data-centers),
effective immediately, according to the city.

It is narrower than many: it suspends new applications, rezoning requests and
permits for construction or expansion of data centers with electrical loads
over 75 megawatts. Smaller facilities are not covered. The city says it can
lift the moratorium early if the council approves zoning-code amendments for
data centers before the end date.

Next door, [KGOU reported](https://www.kgou.org/energy/2026-11-11/central-oklahoma-cities-extend-pause-on-data-center-development)
that Edmond is continuing its own pause until the end of next June, and that
Edmond's covers all data centers rather than only large ones.

## Tulsa: extended Dec. 2, to March 31

Tulsa's moratorium, adopted in March at the request of Councilor Laura
Bellis, was set to expire at the end of December,
[per Public Radio Tulsa](https://www.publicradiotulsa.org/local-regional/2026-11-19/tulsa-councilors-likely-to-pass-data-center-moratorium-extension).
On Dec. 2 the City Council
[voted unanimously to extend it through March 31, 2027](https://www.newson6.com/tulsa-oklahoma-news/tulsa-data-center-moratorium-retail-pet-sale-ban);
[KJRH notes](https://www.kjrh.com/news/local-news/council-extends-data-center-moratorium-oks-ordinance-that-would-effectively-close-tulsa-petland)
that one councilor was absent.

Tulsa's extension is short on purpose. According to the
[Tulsa Flyer](https://tulsaflyer.org/2026/12/02/government/post/tulsa-data-center-moratorium-likely-extension-through-2027/),
the pause lasts until new regulations are adopted or until March 31,
whichever comes first. The Flyer describes the zoning changes the city's
planning department recommended in October: a separate data center category
split into three size classes, hyperscale facilities allowed only in
moderate or heavy industrial districts, a 1,500-foot setback for buildings
and outdoor equipment from agricultural or residential districts, and a
500-foot landscape buffer around large sites. Those are recommendations, not
law. Planning director Susan Miller told the Flyer the second reading would
not come until January, and the rules take effect 30 days after the mayor
signs and they are published.

## Frederick County, Maryland: extended in September, and now in court

Frederick County's pause on new data center applications began July 1 and
was originally set to run through Dec. 31, 2026. On Sept. 14, County
Executive Jessica Fitzwater extended it to July 1, 2027, the
[Frederick News-Post reported](https://www.yahoo.com/news/politics/articles/updated-data-center-developer-sues-035900545.html),
on the same day she rejected a proposed development rights and
responsibilities agreement with the developer Catellus.

In October, Quantum Maryland LLC, managed by Catellus, sued the county,
Fitzwater and the Planning Commission in Frederick County Circuit Court,
according to the same report. The complaint argues zoning authority belongs
to the County Council, not the executive, and asks the court to overturn the
moratorium and award damages. Fitzwater called the suit "rife with factual
errors and outright lies" and said the county would fight it. We have not
found a ruling.

Anyone reading a December 2026 end date for Frederick County, as our
tracker showed until this week, is reading a date that was superseded three
months ago.

## Nashville: lapsed Dec. 1, not renewed

Nashville is the counterexample. Metro Council adopted permanent data
center regulations in July, and its temporary moratorium expired on Dec. 1.
The
[Nashville Banner reported](https://nashvillebanner.com/2026/11/25/nashville-data-center-moratorium-expiration-litigation/)
the week before that no extension had been filed. A spokesperson for the
mayor told the Banner there was "not currently a plan to extend" it.
Councilmember Rollin Horton said it made sense to rely on the permanent rules
instead.

Community groups including Stand Up Nashville, the Nashville NAACP and the
Sierra Club's Middle Tennessee Group
[asked the council to extend it anyway](https://www.newschannel5.com/news/nashville-data-center-moratorium-ends-as-metro-council-advances-new-regulation),
NewsChannel 5 reported, pointing to a mayor's impact assessment that
identified 13 areas needing further evaluation. As the pause ended, the council
passed the first of three readings of a bill that would require data center
operators to submit and guarantee plans for decommissioning their
facilities.

Nashville shows what the end of a pause does and does not change. The July
zoning rules stay in force. But the DC Blox project near the zoo, which was
filed before them, is still being fought over in federal court and at the
Board of Zoning Appeals, and Metro's zoning administrator told the Banner
the filing is subject to the rules in effect when it was made. A moratorium
that ends does not reopen anything already filed, and one that is extended
does not close it.

---

## What to check if your pause is about to run out

- **Pull the latest agenda and minutes, not the original story.** Cumberland
  County voted the day before its deadline. Frederick County's extension was
  an executive order in September. Neither would show up in a search for the
  June news coverage.
- **Read the new end date and the early-exit clause together.** Oklahoma
  City, Tulsa and Cumberland County can all end their pauses early once
  regulations pass. The real deadline is the vote on the rules.
- **Check what the pause covers.** Oklahoma City's applies only above 75
  megawatts. Cumberland County's stops at the county's zoning jurisdiction.
- **Find out what's already filed.** In Nashville and elsewhere, projects
  filed before a rule took effect are arguing that it does not apply to
  them.
- **Tell us when we're wrong.** Our entries for Oklahoma City, Tulsa,
  Frederick County and Cumberland County still showed December end dates
  when we started this post; they are corrected now. Each entry links to its
  source and the date we read it; if your locality's has moved on, the newer
  document is what we need.

**See also:** [Moratorium tracker](/moratoriums.html) ·
[Cumberland County, NC](/communities/cumberland-county-nc.html) ·
[Oklahoma City, OK](/communities/oklahoma-city-ok.html) ·
[Tulsa, OK](/communities/tulsa-ok.html) ·
[Edmond, OK](/communities/edmond-ok.html) ·
[Frederick County, MD](/communities/frederick-county-md.html) ·
[Nashville, TN](/communities/nashville-tn.html)
""",
    },
    {
        "id": "week-in-review-2026-12-13",
        "art": "review",
        "section": "stories",
        "title": (
            "Week in Review: Fayetteville Passes the Moratorium It Rejected "
            "in August, Google Tells a Virginia Judge Its Stop-Work Order "
            "Doesn't Cover Its Own Construction, and Amazon Buys Land Just "
            "Outside Aurora's Moratorium Line"
        ),
        "seo_title": "Fayetteville's moratorium, Google's VA fight: review",
        "date": _dt.date(2026, 12, 13),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "North Carolina", "Virginia",
                 "West Virginia", "Colorado", "South Carolina", "Georgia",
                 "California", "lawsuit", "FOIA", "community"],
        "summary": (
            "Fayetteville, North Carolina's council voted 7-3 to pass the "
            "180-day data center moratorium it had let fail back in August. "
            "In Botetourt County, Virginia, Google's data center developer "
            "told the judge who voided the county's deal with it over an "
            "open-meetings violation that its stop-work order doesn't cover "
            "the construction work actually happening at the site. Amazon "
            "bought 150 acres in Aurora, Colorado in the one part of the "
            "city its data center moratorium doesn't reach. Plus: one West "
            "Virginia data center's construction pauses over financing while "
            "a new economist's study challenges another's jobs claims, "
            "Spartanburg County, South Carolina advances three more projects "
            "each built to fit under its moratorium's size cap, and Savannah "
            "and Pittsburg both buy themselves more time with moratorium "
            "extensions that don't touch what's already approved."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days, what they mean
for communities. This week two stories
are about a pause finally catching up to a project, two are about the lines
a moratorium draws — on a map and in megawatts — and the rest are reminders
that buying more time is not the same as deciding anything.

---

### 1. Fayetteville, North Carolina passes the 180-day data center moratorium its council let fail in August

**What happened:** Fayetteville's City Council voted 7-3 on Dec. 7 to approve
a 180-day moratorium pausing new data center development applications,
according to [CBS17](https://www.cbs17.com/news/local-news/cumberland-county-news/fayetteville-city-council-approves-180-day-moratorium-on-data-centers/),
[CityView NC](https://www.cityviewnc.com/stories/fayetteville-reverses-course-enacts-180-day-data-center-moratorium/),
the [Greater Fayetteville Business Journal](https://bizfayetteville.com/government/2026/12/8/fayetteville-city-council-votes-yes-to-data-center-moratorium/6153)
and [Cardinal Pine](https://cardinalpine.com/local/fayetteville-city-center-data-centers/).
CityView NC reported 14 speakers addressed the council at the same day's
public hearing, all in favor of the pause; Mayor Mitch Colvin and Mayor Pro
Tem Derrick Thompson voted against it. CBS17 reported the ordinance also
creates a task force required to hold at least three public meetings and
report recommendations within 120 days.

**Why it matters:** This is the same council that spent most of 2026 moving
in the other direction — postponing a moratorium vote in the spring, then
letting a motion to pause fail later in the year and passing a separate
data-center zoning ordinance in October instead. CityView NC and Cardinal
Pine both describe December's vote as the council reversing course rather
than following through on a plan already in motion.

**Context: a council that rejects a moratorium once hasn't closed the
question for good.** A failed motion is a vote on that specific ordinance,
at that specific meeting, with that specific council majority, not a
permanent ruling that the idea can never come back. In Fayetteville,
residents kept speaking at hearings after the earlier loss, and the pause
passed months later, after a separate process (here, the October zoning
ordinance) had already done some of the groundwork. See the
[North Carolina state page](/states/north-carolina.html), the
[community page for Fayetteville](/communities/fayetteville-nc.html), our
[moratorium tracker](/moratoriums.html), and our earlier look at
[North Carolina's August moratorium wave](/blog/nc-august-moratorium-wave-2026).

*Sources: [CBS17, Dec 8](https://www.cbs17.com/news/local-news/cumberland-county-news/fayetteville-city-council-approves-180-day-moratorium-on-data-centers/);
[CityView NC, Dec 9](https://www.cityviewnc.com/stories/fayetteville-reverses-course-enacts-180-day-data-center-moratorium/);
[Greater Fayetteville Business Journal, Dec 8](https://bizfayetteville.com/government/2026/12/8/fayetteville-city-council-votes-yes-to-data-center-moratorium/6153);
[Cardinal Pine](https://cardinalpine.com/local/fayetteville-city-center-data-centers/)*

---

### 2. Botetourt County, Virginia: Google's developer tells the judge who halted its data center that the stop-work order doesn't cover its own construction

**What happened:** A Virginia circuit judge, Michael Doucette, ruled Nov. 23
that Botetourt County's Board of Supervisors violated the state's
open-meetings law when it approved a 2025 "performance agreement" with
developer Helio Capital LLC — representing Google — for a data center
campus at the Botetourt Center at Greenfield, voiding that vote and ordering
a stop to work performed under the agreement until the county holds a
properly noticed public hearing and votes again, as
[Cardinal News](https://cardinalnews.org/2026/11/23/judge-halts-google-data-center-construction-in-botetourt-county-orders-public-hearing/)
and [WDBJ7](https://www.wdbj7.com/2026/11/23/judge-orders-construction-stop-google-data-center-botetourt-county/)
reported at the time, and as we
[covered ourselves](/blog/botetourt-google-foia-ruling-walk-on-vote-2026).
This week, Cardinal News
[reported](https://cardinalnews.org/2026/12/07/google-tells-judge-it-should-continue-work-at-botetourt-data-center-site-despite-his-ruling-against-it/)
that Helio's lawyer told the judge in a letter that the stop-work order
doesn't bind the company, because "no construction or related activities
are being performed pursuant to the June 24, 2025, performance agreement" —
arguing the site work happening now, which the county has described as
grading and stabilization, falls outside what the voided agreement covered.
Robert Dallas, the resident who brought the original suit, disputes that
through his own lawyer, who argues any work beyond basic ground
stabilization is covered and should stop. No outlet has reported a ruling
on that specific dispute yet.

**Why it matters:** The November ruling didn't say the data center can never
be built — it said the county broke the law in how it approved the deal,
and ordered a do-over hearing and vote. This week's fight is narrower, and
arguably more urgent for the resident who sued: whether Google can keep
moving dirt at the site while that do-over is still pending, which turns
entirely on how "activities performed pursuant to the agreement" gets read.

**Context: a stop-work order's scope is its own legal fight, separate
from the ruling that created it.** An order that voids a government
approval and halts "work" under it doesn't settle what counts as that work.
A developer can argue in good faith that site preparation pre-dates or sits
outside the voided agreement; a resident can argue the opposite. The case
now turns on two separate questions, whether the approval was valid and
what the resulting order actually stops, not just the headline verdict.
See the [Virginia state page](/states/virginia.html), the
[community page for Botetourt County](/communities/botetourt-county-va.html),
the [project dossier](/projects/google-botetourt-greenfield-va.html), and
our [permit paper-trail tools](/projects.html#records) for tracking a
project's own public record.

*Sources: [Cardinal News, Dec 7](https://cardinalnews.org/2026/12/07/google-tells-judge-it-should-continue-work-at-botetourt-data-center-site-despite-his-ruling-against-it/);
[Cardinal News, Nov 23](https://cardinalnews.org/2026/11/23/judge-halts-google-data-center-construction-in-botetourt-county-orders-public-hearing/);
[WDBJ7, Nov 23](https://www.wdbj7.com/2026/11/23/judge-orders-construction-stop-google-data-center-botetourt-county/);
[WSET, Nov 23](https://wset.com/news/local/judge-rules-botetourt-county-google-data-center-deal-violated-law-halts-construction-november-2026)*

---

### 3. West Virginia: one data center's construction pauses over financing while a new study challenges another's jobs claims

**What happened:** In Mason County, Nscale — developer of the "Monarch
Compute Campus" — began winding down construction around Dec. 9-10, citing
a delay in financing, according to
[Construction Dive](https://www.constructiondive.com/news/anthropic-data-center-provider-nscale-pauses-west-virginia-project/877153/),
[TechCrunch](https://techcrunch.com/2026/12/10/nscales-anthropic-data-center-on-hold-as-nvidias-austerity-bites/)
and [Bisnow](https://www.bisnow.com/news/national/data-center-capital-markets/neocloud-company-pauses-work-on-anthropic-data-center-project).
TechCrunch reported the holdup traces to a delayed Nvidia credit guarantee
the project needs to close bridge financing; Nscale told outlets it still
intends to build the campus and expects financing to close in the first
quarter of 2027. The site underlies a multi-year compute deal in which
Anthropic agreed to lease capacity from Nscale — the kind of AI
compute contract increasingly financing data center construction
nationwide. Separately, in Tucker County, an economic-impact study released
around Dec. 8 and commissioned by the opposition group Tucker United —
written by Ball State economist Dr. Michael Hicks — concluded that
Fundamental Data's proposed "Ridgeline" project, a roughly 1,656-megawatt
gas power plant and data center proposed on 500 acres between the towns of
Thomas and Davis, would produce no net job growth for the county, lower
area home values, and only a limited benefit to the local government
budget, according to
[Route Fifty / West Virginia Watch](https://www.route-fifty.com/infrastructure/2026/12/tucker-county-data-center-could-result-no-jobs-plummeting-home-values-according-study/417654/).
The outlet reported the study drew on outcomes at other data center sites,
including in rural Texas, and explicitly excluded any effect on the county's
tourism economy. Fundamental Data did not comment on the study to the
outlet. Tucker United separately has a pending legal challenge to the air
permit West Virginia's environmental regulator already issued for the
project.

**Why it matters:** A financing pause and a published economic study put
pressure on a project in different ways. Nscale's holdup is a market
signal — bridge financing tied to a single supplier's guarantee fell
through, and the company says it can still close that gap next quarter.
The Tucker County study doesn't touch financing at all; it's a public
counter-argument to the jobs and tax-revenue case a developer makes to win
local support, and it stays available to residents whether or not the
project ever breaks ground.

**Context: both sets of numbers come from interested parties.**
A developer's jobs projection is the developer's figure; an opposition
group's commissioned study is the opposition group's figure. Route
Fifty reported the Hicks study leaned on comparisons to other sites rather
than a count specific to the Ridgeline project itself, and a state
commerce-department page separately promotes hundreds of permanent jobs at
the site. Neither side's number is independently audited. See the
[West Virginia state page](/states/west-virginia.html), the
[community page for Mason County](/communities/mason-county-wv.html), and
the [community page for Tucker County](/communities/tucker-county-wv.html).

*Sources: [Construction Dive](https://www.constructiondive.com/news/anthropic-data-center-provider-nscale-pauses-west-virginia-project/877153/);
[TechCrunch, Dec 10](https://techcrunch.com/2026/12/10/nscales-anthropic-data-center-on-hold-as-nvidias-austerity-bites/);
[Bisnow](https://www.bisnow.com/news/national/data-center-capital-markets/neocloud-company-pauses-work-on-anthropic-data-center-project);
[Route Fifty / West Virginia Watch, Dec 8](https://www.route-fifty.com/infrastructure/2026/12/tucker-county-data-center-could-result-no-jobs-plummeting-home-values-according-study/417654/)*

---

### 4. Aurora, Colorado: Amazon buys land in the one part of the city its data center moratorium doesn't reach

**What happened:** Amazon Data Services paid $78.65 million for roughly 150
acres near Denver International Airport, in a part of Aurora that the
city's own data center moratorium does not cover, according to county
records reported by
[9News](https://www.9news.com/article/money/business/amazon-buys-land-possible-data-center-aurora/73-d0653b07-2b6c-407f-8505-cbccd8a93032)
and independently confirmed by
[Wisevoter](https://wisevoter.com/world/us/co/aurora/2026/12/09/amazon-buys-aurora-data-center-site).
Amazon told 9News it is only "exploring" the site; the city said any future
application would be judged under whatever rules are in effect when it's
actually filed, not necessarily today's moratorium. 9News separately noted
Microsoft has its own pending data center application near E-470 and East
56th Avenue — inside the moratorium's boundary, unlike Amazon's new parcel.

**Why it matters:** Aurora's council passed its moratorium on Nov. 23, hours
after a different developer, Vantage, dropped its own proposed site in the
city, as we
[covered at the time](/blog/aurora-colorado-moratorium-trident-vantage-2026)
— and that pause only covers part of the city and exempts applications
already accepted. Amazon's purchase is the same pattern showing up on a map
instead of in an ordinance's exemption clause: a company buying land just
outside the boundary a city drew, rather than inside it.

**Context: a moratorium's map is as important as its text.** A
geographically partial pause creates an obvious incentive to site a project
on the other side of the line, the same way a size-based exemption creates
an incentive to build just under the threshold. Whether a pause reaches a
specific project depends on whether the parcel is inside the mapped
boundary, not just inside the city limits.
See the [Colorado state page](/states/colorado.html), the
[community page for Aurora](/communities/aurora-co.html), and our
[moratorium tracker](/moratoriums.html).

*Sources: [9News, Dec 9](https://www.9news.com/article/money/business/amazon-buys-land-possible-data-center-aurora/73-d0653b07-2b6c-407f-8505-cbccd8a93032);
[Wisevoter, Dec 9](https://wisevoter.com/world/us/co/aurora/2026/12/09/amazon-buys-aurora-data-center-site)*

---

### 5. Spartanburg County, South Carolina advances three more data centers, each built to fit under the moratorium's own size cap

**What happened:** Spartanburg County Council advanced three AIB Data
Centers projects through second reading at a Dec. 7 special meeting on
development agreements and tax incentives, according to
[FOX Carolina](https://www.foxcarolina.com/2026/12/07/spartanburg-county-council-holding-special-meeting-proposed-data-centers-tax-credits/)
and [WSPA 7News](https://www.wspa.com/). Multiple residents were removed
from the chamber amid heated exchanges, FOX Carolina and WSPA both reported;
Eric Allison, who runs the Facebook group "No Data Centers in Spartanburg,"
called council members "cowards" and said they should resign. Two days
later, FOX Carolina
[reported](https://www.foxcarolina.com/2026/12/09/aib-data-centers-says-it-is-working-be-good-neighbor-spartanburg-county-weighs-data-center-projects/)
an AIB Data Centers vice president said the company is "working to be a good
neighbor," and that each AIB facility will draw 65 megawatts or less — the
cap the county's own moratorium amendments allow for new data centers sited
in its industrial parks. The county's one-year moratorium passed 5-1 in
September and applies only to facilities above that 65-megawatt threshold;
final third-reading votes on three further AIB projects are scheduled for
Dec. 14.

**Why it matters:** Spartanburg didn't ban data centers — it banned the
large ones and left a door open for anything sized under the cap it wrote.
AIB's own framing of its projects, staying "at or under" that number, shows
a developer treating the moratorium's threshold less as a prohibition and
more as a design spec to build to.

**Context: a size-based moratorium is a line companies can design
around.** When an ordinance exempts facilities below a megawatt (or
square-footage, or acreage) threshold, that number becomes public
information a developer can engineer toward, including by proposing
several smaller facilities instead of one large one. A string of "just
under the cap" proposals can add up to more total load than the
moratorium was written to stop. See the
[South Carolina state page](/states/south-carolina.html), the
[community page for Spartanburg County](/communities/spartanburg-county-sc.html),
and our [moratorium tracker](/moratoriums.html).

*Sources: [FOX Carolina, Dec 7](https://www.foxcarolina.com/2026/12/07/spartanburg-county-council-holding-special-meeting-proposed-data-centers-tax-credits/);
[WSPA 7News, Dec 7](https://www.wspa.com/);
[FOX Carolina, Dec 9](https://www.foxcarolina.com/2026/12/09/aib-data-centers-says-it-is-working-be-good-neighbor-spartanburg-county-weighs-data-center-projects/)*

---

### 6. Savannah and Pittsburg both buy themselves more time — without touching what's already approved

**What happened:** Savannah, Georgia's City Council unanimously voted this
week to extend its data center moratorium by 60 days, pushing the new
expiration to April 13, 2027, according to
[WTOC](https://www.wtoc.com/2026/12/08/savannah-extend-data-center-moratorium/)
and [Wisevoter](https://wisevoter.com/world/us/ga/savannah/2026/12/12/savannah-extends-data-center-moratorium).
WTOC reported Mayor Van Johnson said the city needs more time to decide what
data-center rules to put in place; the original 155-day moratorium, covering
large-load facilities of 10 megawatts or more, was adopted unanimously back
in [August](https://www.wtoc.com/2026/08/28/savannah-city-council-approves-155-day-moratorium-large-scale-data-centers/).
In Pittsburg, California, the City Council voted unanimously on Dec. 8 to
add 60 more days to its own data center moratorium, according to
[Wisevoter](https://wisevoter.com/world/us/ca/pittsburg/2026/12/09/pittsburg-extends-data-center-moratorium),
which reported the city's community and economic development director,
Jordan Davis, said Pittsburg has received zero new data-center applications
since the original 45-day pause took effect in October. That original
moratorium, as
[KTVU](https://www.ktvu.com/news/pittsburg-approves-45-day-data-center-moratorium-amidst-heated-pushback)
and [Local News Matters](https://localnewsmatters.org/2026/10/28/pittsburg-data-center-moratorium/)
both reported at the time, does not cover Phase 1 of AVAIO Digital's
already-approved 99-megawatt "Project Perseus" facility — a carve-out
opponents called "completely useless" when the moratorium first passed.

**Why it matters:** Neither city has decided anything permanent. Savannah
is still working out what data-center rules it will eventually allow;
Pittsburg's extension buys more time for a council that, by its own
telling, hasn't had a new application to act on since October anyway — and
the one large project already in the pipeline keeps moving regardless of
either pause.

**Context: an extension renews a pause, it doesn't rewrite what the
pause covers.** A carve-out written into a moratorium's first version, for
an already-approved project, a specific site, or anything else, persists
through every renewal unless the council amends it. "The moratorium was
extended" means a deadline moved; it doesn't say whether anything that was
previously allowed to proceed is still allowed to proceed. See our
[moratorium tracker](/moratoriums.html), the
[community page for Savannah](/communities/savannah-ga.html), the
[community page for Pittsburg](/communities/pittsburg-ca.html), and our
piece on [California's moratorium wave](/blog/california-moratorium-wave-2026).

*Sources: [WTOC, Dec 8](https://www.wtoc.com/2026/12/08/savannah-extend-data-center-moratorium/);
[Wisevoter, Dec 12](https://wisevoter.com/world/us/ga/savannah/2026/12/12/savannah-extends-data-center-moratorium);
[WTOC, Aug 28](https://www.wtoc.com/2026/08/28/savannah-city-council-approves-155-day-moratorium-large-scale-data-centers/);
[Wisevoter, Dec 9](https://wisevoter.com/world/us/ca/pittsburg/2026/12/09/pittsburg-extends-data-center-moratorium);
[KTVU](https://www.ktvu.com/news/pittsburg-approves-45-day-data-center-moratorium-amidst-heated-pushback);
[Local News Matters, Oct 28](https://localnewsmatters.org/2026/10/28/pittsburg-data-center-moratorium/)*

---

### What to watch next week

- **Fayetteville, NC** — whether the new task force's required public
  meetings produce a permanent ordinance before the 180-day pause lapses in
  early June
- **Botetourt County, VA** — whether Judge Doucette rules on what the
  stop-work order actually covers, and whether the county schedules its
  court-ordered do-over hearing
- **Mason County, WV** — whether Nscale's bridge financing actually closes
  in the first quarter of 2027 as the company projects
- **Tucker County, WV** — whether Fundamental Data responds to the Hicks
  study, and the outcome of Tucker United's pending challenge to the
  project's air permit
- **Aurora, CO** — whether Amazon files an actual application for the
  DIA-area parcel, and what rules the city applies if it does
- **Spartanburg County, SC** — the Dec. 14 third-reading vote on three more
  AIB Data Centers projects
- **Savannah, GA / Pittsburg, CA** — what permanent rules, if any, either
  council adopts before its extended pause runs out

---

*Every Sunday we cover the week's most important data center stories,
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "colossus-2-southaven-nox-satellite-study-2026",
        "art": "oversight",
        "section": "stories",
        "title": "A NASA Satellite Watched xAI's Southaven Turbines Switch On. The Plume Drifted Toward Memphis Homes and Schools.",
        "seo_title": "xAI Southaven Turbines: Satellite NOx Study, Explained",
        "date": _dt.date(2026, 12, 12),
        "author": "GridWatch AI",
        "tags": ["air quality", "gas turbines", "xAI", "Memphis", "Southaven", "Clean Air Act", "NAACP"],
        "summary": (
            "A peer-reviewed MIT and Carbon Mapper study, reported by The New York "
            "Times on Dec. 8, used NASA's TEMPO satellite to measure nitrogen "
            "oxides from the 69 portable gas turbines powering SpaceX's Colossus 2 "
            "data center. It found almost nothing before the turbines ran and about"
            " 870 kg of NOx an hour after, enough that even the low end of the "
            "estimate would rank the site among the 14 largest power-plant NOx "
            "emitters in the country. Mississippi says no rule was broken. Here is "
            "what the study shows, and what it doesn't."
        ),
        "body": """\
For most of the last eighteen months, the argument over the gas turbines
powering Elon Musk's AI data centers in Memphis has been an argument about
paperwork: which turbines needed a permit, whether "temporary" trailer-mounted
units count, and whether the people breathing the exhaust can sue. This week
the argument got a number measured from orbit.

On Dec. 8, The New York Times
[reported](https://www.nytimes.com/interactive/2026/12/08/climate/spacex-ai-data-center-memphis-pollution.html)
that satellite data showed a nitrogen dioxide plume growing over the turbine
site in Southaven, Mississippi, that supplies SpaceX's Colossus 2 data center
across the state line in Memphis — and spreading over residential streets,
toward Memphis neighborhoods and schools. The data comes from a peer-reviewed
study in the
[Proceedings of the National Academy of Sciences](https://www.pnas.org/doi/10.1073/pnas.2629795123),
"Quantifying AI Data Center Nitrogen Oxide (NOx) Emissions From Space," by
Kevin Gauld and Daniel Varon of MIT and Nicholas Balasus and Daniel Cusworth
of the nonprofit Carbon Mapper. MIT published its
[own summary](https://news.mit.edu/2026/data-centers-can-produce-pollution-detectable-from-space-1208).
Unless noted, the figures below come from the Times article and MIT's
summary, which agree.

## What the study measured

The researchers used NASA's TEMPO satellite, launched in April 2023, which
takes hourly readings at a resolution of roughly 4 square kilometers. They
compared two-week averages against a pre-turbine baseline, threw out
low-wind hours, rotated each image to line up with the wind, and checked the
method against smokestack measurements from seven U.S. power plants.

What they found:

- **Before:** around the Southaven site, nitrogen dioxide was low before the
  turbines ran. SpaceX acquired the first trailer-mounted turbines in August
  2025.
- **The ramp:** by December 2025, NOx emissions had jumped to about
  **530 kg per hour**, then climbed sharply as more turbines arrived.
- **After:** from February 2026 on, emissions averaged roughly **870 kg per
  hour**, reaching about **1,250 kg per hour** in August 2026, the end of the
  study window.
- **For scale:** the nearby Tennessee Valley Authority power plant, a
  permanent facility with modern pollution controls, averaged about **21 kg
  per hour** over the same period, measured by its own smokestack monitors.
  Even at the low end of the study's uncertainty range, the Times reports,
  the turbine site would rank among the **14 largest power-plant NOx emitters
  in the United States**.
- **At one home:** around the house of a Southaven mother of three who lives
  less than half a mile from the plant, average nitrogen dioxide from April
  through August 2026 was more than double the level in the same months of
  2025, per the Times. She told the paper two of her children have developed
  respiratory problems since the turbines started.

The plant ran **69 portable turbines, 55 of them without emissions-control
equipment**. SpaceX classified them as "mobile sources," which kept them out
of Clean Air Act permitting. Had all of them carried standard controls, the
authors told the Times, the pollution would have been too low for the
satellite to see.

### The "19 times" figure — two framings

"19 times" appears in almost every headline about this study, and the two
main sources frame it differently:

- The **Times** reports that the 870 kg/hour average is roughly 19 times the
  maximum hourly rate allowed under the Mississippi permit for the **41
  permanent turbines** the state approved in March 2026 — the plant that is
  supposed to replace the temporary fleet. That permit limit is a three-hour
  average.
- **MIT** describes the same ratio as 19 times what the data center would be
  expected to emit on turbines with standard emissions-control technology.

These are consistent — the permanent plant's limit assumes modern controls —
but neither says the temporary turbines broke their own permit. They had
none. Stated precisely, the temporary turbines emitted about 19 times the
hourly rate Mississippi allows for the permanent plant built to replace them.

NOx matters because it is a family of gases that includes nitrogen dioxide,
which the Clean Air Act regulates and which is linked to respiratory illness,
heart disease and premature death. Our [health risks page](/health-risks.html)
covers the research on combustion pollution near homes, with sources.

## What the study does not say

The authors and outside experts are candid about the limits, and anyone citing
this should be too.

- **Satellites don't measure smokestacks directly.** TEMPO sees sunlight
  reflected through a column of air reaching about six miles up. Researchers
  combine that with modeled winds and chemistry to work back to an emission
  rate. Ground-level concentrations depend heavily on weather. MIT's summary
  quotes Gauld describing "noisy and coarse single-pass estimates," which is
  why the team averaged over two weeks.
- **The uncertainty cuts both ways.** Da Pan, a Georgia Tech atmospheric
  chemist not involved in the study, told the Times the conclusions were
  fundamentally sound and that actual emissions could be higher. He also
  noted a small share of the NOx could come from trucks and construction
  equipment on site — not enough, in his view, to change the conclusion.
- **It measures emissions, not illness.** The study quantifies what left the
  site. It does not attribute any individual's health problem to the plant.
- **Know who is who.** Varon has been retained as an expert witness by the
  plaintiffs in the NAACP lawsuit against the company; Gauld has not, per a
  correction the Times appended. The Times itself is suing SpaceX's AI
  subsidiary over alleged copyright violations, a conflict the paper
  disclosed. Expect both points to be raised by the other side.

**SpaceX's side.** The company did not answer the Times' questions before
publication. Afterward, it repeated points the article already made, such as
that satellites cannot directly detect a plant's emissions. In court filings
in the NAACP case, it has cited a consultant's analysis finding no
significant pollution spikes on regulators' public ground monitors. The MIT
authors told the Times that monitors miles from the plant could miss a plume
carried aloft by the wind.

## How the turbines got there, and where it stands

The satellite data lands in the middle of a fight we have tracked on the
[Colossus 2 project dossier](/projects/colossus-2.html):

- **August 2025:** the first temporary turbines arrive, classified as mobile
  sources.
- **March 10, 2026:** the Mississippi Environmental Quality Permit Board
  unanimously grants xAI affiliate MZX Tech a permit for **41 permanent**
  turbines, over residents' objections
  ([Mississippi Free Press](https://www.mississippifreepress.org/mississippi-permit-board-grants-xais-request-for-41-southaven-gas-turbines-to-power-memphis-data-center/)).
- **April 14, 2026:** the NAACP and its Mississippi State Conference,
  represented by Earthjustice and the Southern Environmental Law Center, sue
  xAI and MZX Tech under the Clean Air Act in the
  [U.S. District Court for the Northern District of Mississippi](https://earthjustice.org/case/xai-illegal-gas-power-plant-data-center-colossus).
- **May 6, 2026:** the plaintiffs
  [ask for a preliminary injunction](https://earthjustice.org/press/2026/naacp-asks-court-for-emergency-action-to-stop-illegal-air-pollution-from-xais-data-center-power-plant)
  to halt the unpermitted turbines.
- **June 2026:** the Justice Department intervenes on the company's side and
  asks the court to dismiss, arguing communities have no right to bring the
  challenge ([TechCrunch](https://techcrunch.com/2026/06/16/doj-claims-xais-unpermitted-gas-turbines-are-a-matter-of-national-economic-and-energy-security/)).
- **July 2026:** under an agreement with Mississippi regulators, the company
  may keep running the portable turbines if it retires them by **July 2027**,
  with the first 11 scheduled to shut down in August 2026, per the Times and
  [DeSoto County News](https://desotocountynews.com/mississippi-news/state-sets-dates-to-retire-temporary-xai-turbines-but-allows-some-to-go-past-original-deadline/).
  The state set **no emissions caps** on the temporary turbines, and the
  Mississippi Department of Environmental Quality told the Times it does not
  consider the company in violation, because its rules apply only to the
  permanent turbines.
- **October 30, 2026:** the court
  [denies xAI's motion to dismiss](https://earthjustice.org/case/xai-illegal-gas-power-plant-data-center-colossus).
  The case is pending.
- **November 2026:** the company says it has connected the site to the TVA
  grid and begun moving to permanent turbines with modern controls. The Times
  notes it is unclear how much power still comes from the temporary units.
  Southaven Mayor Darren Musselwhite said at a public meeting this month that
  all but 21 of the 69 were winding down, with about a dozen to remain active
  by the end of December.

Meanwhile, the Times reports the EPA is expected to propose a rule that would
classify portable turbines as mobile sources exempt from Clean Air Act
permitting — writing the Southaven approach into federal policy.

## Why this matters beyond Memphis

Southaven is not an outlier in kind, only in how well it has been measured.
The Times counts an estimated **74 gas-burning plants** planned to power U.S.
data centers, more than 140 gigawatts of capacity, and notes there is no
reliable public count of portable generators already running.

The practical problem in every turbine fight has been proof. Residents can
hear a turbine and smell exhaust, but a permit hearing wants numbers, and the
only numbers usually come from the operator's own application. A
peer-reviewed measurement from a public NASA instrument is independent of the
company, covers the period before and after the plant switched on, and
publishes its method. And it showed that the regulators' own ground monitors
were not positioned to see what happened.

In Southaven, the gap between a plume visible from space and one that isn't
came down to equipment: 55 of the 69 portable units had no emissions
controls, Mississippi set no emissions caps on the temporary fleet, and the
regional monitors the company cites sit miles from the plant.

## See also

- [Colossus 2 project dossier](/projects/colossus-2.html) — every dated event,
  with sources
- [Southaven, MS community briefing](/communities/southaven-ms.html) and
  [Memphis, TN community briefing](/communities/memphis-tn.html)
- [Mississippi](/states/mississippi.html) and
  [Tennessee](/states/tennessee.html) state pages
- Our earlier [oversight-gaps roundup](/blog/oversight-gaps-agency-shopping-2026),
  on how "temporary" equipment classifications sidestep air permits
- [Health risks of data centers](/health-risks.html)
""",
    },
    {
        "id": "vineland-class-action-microsoft-nebius-dataone-complaint-2026",
        "art": "oversight",
        "section": "stories",
        "title": "Vineland Neighbors Sued Microsoft, Nebius and DataOne Over Noise. Here Is What the 57-Page Complaint Asks For.",
        "seo_title": "Vineland Data Center Lawsuit: What the Complaint Says",
        "date": _dt.date(2026, 12, 9),
        "author": "GridWatch AI",
        "tags": ["New Jersey", "Vineland", "lawsuits", "noise", "Microsoft", "Nebius", "DataOne"],
        "summary": (
            "Three Vineland homeowners filed a federal class action on December 2 "
            "against DataOne, Nebius and Microsoft over generator noise. We read the "
            "complaint: five claims, a class drawn by street and lake boundaries, no "
            "decibel readings, and no trespass count despite what the press release says."
        ),
        "body": """\
On December 2, three Vineland homeowners filed a federal class action over
noise from the DataOne data center on the city's south side. The case is
[*Hernandez v. DataOne USA LLC*, No. 1:26-cv-15404](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf),
in the U.S. District Court for the District of New Jersey. It is the first
suit over this site to name Microsoft and Nebius alongside DataOne,
[according to WHYY](https://whyy.org/articles/vineland-new-jersey-data-center-lawsuit/).

About twenty outlets covered the filing, and the headlines leaned on the
phrase "jet engine" and a figure of 10,000 neighbors. The
[57-page complaint](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf),
which the New Jersey Monitor published in full, is more specific than the
coverage, and in a few places it says less than the headlines do. Here is
what is actually in it.

One caution first. A complaint is one side's account. Nothing in it has been
tested in court, no defendant has answered it, and no class has been
certified.

## Who is suing, and who is being sued

The plaintiffs are Jason Hernandez, Amber Ayrer and Sharon Freeman. The
complaint puts their homes about
[three quarters of a mile, one quarter of a mile and one third of a mile](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf)
from the campus. Each describes a constant engine-like hum that is worst at
night and that makes it hard to sleep even with the doors and windows shut.

There are five defendants: DataOne USA LLC, DataOne Vineland LLC, Nebius
Group N.V., Nebius, Inc. and Microsoft Corporation. The plaintiffs are
represented by two national firms, Lieff Cabraser Heimann & Bernstein and
Weitz & Luxenberg, which
[announced the suit](https://www.lieffcabraser.com/2026/12/lieff-cabraser-and-co-counsel-announce-federal-class-action-lawsuit-for-data-center-harms-against-microsoft-nebius-and-dataone/)
the day it was filed.

## The five claims

The complaint pleads five causes of action: private nuisance, public
nuisance, nuisance per se, negligence, and negligence per se.

The firms' press release
[lists trespass](https://www.lieffcabraser.com/2026/12/lieff-cabraser-and-co-counsel-announce-federal-class-action-lawsuit-for-data-center-harms-against-microsoft-nebius-and-dataone/)
among the allegations as well. The filed complaint has no trespass count,
and the word does not appear in it.

The negligence per se claim is the one tied to a local law. It does not rest
on a decibel limit. It rests on
[Chapter 473 of the Vineland Code](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf),
which adopts New Jersey's 1953 Public Health Nuisance Code. That code makes
it unlawful to cause "unnecessary noises" that are "so prolonged or
unnatural" as to cause physical discomfort or harm "the lives, health, peace
and comfort" of residents. The complaint notes that Millville's code adopts
the same language.

## What the complaint does not contain

**No sound measurements.** The complaint reports no decibel reading taken at
any home or at the property line. "Jet engine" is how residents describe the
noise, and the complaint presents it that way. It argues that the standard
A-weighted scale understates low-frequency industrial noise, and it cites a
World Health Organization recommendation that average night-time noise stay
under
[40 decibels](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf).
It does not say what the level in Vineland is. Measured evidence, if it
exists, would come later in the case.

**No claim for personal injury.** The complaint describes headaches, nausea
and tinnitus, and the plaintiffs' lawyers
[talked to WHYY](https://whyy.org/articles/vineland-new-jersey-data-center-lawsuit/)
about health effects of long-term noise exposure. But paragraph 156 says
plainly that the plaintiffs "are not seeking recovery here for personal
injuries." The damages sought are for lost use and enjoyment of homes and
lost property value.

**No dollar demand.** The only figure is the statement that the amount in
controversy exceeds
[$5,000,000](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf).
That is the threshold the plaintiffs must allege to bring a class action in
federal court. It is not an estimate of what anyone would receive.

## Who would be in the class

The proposed class is everyone who lived in or owned residential property,
at any time since July 2025, inside an area bounded by
[Elmer Road and Palermo Avenue to the north, Menantico Lake and Menantico Creek to the east, Main Street to the south, and Union Lake and its tributary to the west](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf).
The complaint says that area includes parts of Millville.

The 10,000 figure is an estimate. The complaint alleges it "upon information
and belief," and the attorneys told WHYY that
[more than 10,000 residents within about three miles](https://whyy.org/articles/vineland-new-jersey-data-center-lawsuit/)
could be eligible. The plaintiffs also reserve the right to redraw the
boundaries. A proposed class is not a certified class. A judge has to
approve it, and the defendants can be expected to oppose it.

## What it asks the court to order

The request that matters most to neighbors is an abatement order barring the
defendants from operating the facilities
[unless they can do so in a way that the harms "cease entirely."](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf)
That is a request to stop the noise, with shutdown as the alternative. It is
not, on its face, a request to close the data center for good.

The complaint also asks for restitution or disgorgement, damages for loss of
use and enjoyment up to the date the noise is abated, damages for permanent
loss of market value, punitive or treble damages, and attorneys' fees.

## Why Microsoft is named

Microsoft does not own or run the Vineland campus. The complaint's theory is
that it is not a passive customer either. All of the following are the
plaintiffs' allegations, drawn from Nebius's own securities filings and
investor statements as the complaint cites them:

- Microsoft agreed to pay Nebius about
  [$17.4 billion over five years](https://newjerseymonitor.com/wp-content/uploads/2026/12/Vineland-data-center-lawsuit.pdf)
  for computing capacity at Vineland, with options that could raise the
  total to about $19.4 billion.
- About $7 billion of that is committed as upfront payments, which the
  complaint says helps finance the build.
- Nebius's chief executive told shareholders that Microsoft "has been a part
  of the planning process" on how to power the site.
- Nebius sends Microsoft weekly status reports on the project.

Microsoft's response, given to
[WHYY](https://whyy.org/articles/vineland-new-jersey-data-center-lawsuit/),
was one sentence: "We expect our suppliers and partners to meet all
applicable legal and regulatory obligations." Spokespeople for DataOne and
Nebius said they could not comment on pending litigation.

Whether a company that buys capacity can be held responsible for a
landlord's noise is a legal question this case will have to answer. No court
has ruled on it here.

## Where the generators stand

The noise source the complaint focuses on is the 62 gas generators that the
state Department of Environmental Protection
[fined DataOne $1.07 million](/blog/vineland-dataone-fine-order-2026) for
installing without air permits. The complaint alleges they arrived in
stages: the first in July 2025, 16 running by October 2025, 16 more in
February 2026, and all 62 by June 2026.

They are still running. A DEP spokesman told the
[New Jersey Monitor](https://newjerseymonitor.com/2026/12/03/vineland-data-center-lawsuit/)
that DataOne asked the department last month for permission to operate 58
generators full-time until its planned fuel cells are in place, and that the
department is allowing the generators to operate while it decides. He did
not give a timeline for that decision or for the fuel cells.

## This is not the only case

WHYY counts this as the
[third noise complaint](https://whyy.org/articles/vineland-new-jersey-data-center-lawsuit/)
filed over the site. An earlier federal suit was voluntarily dropped. A
separate class action against DataOne alone is pending in Cumberland County
Superior Court, where Judge James Swift
[denied a motion to dismiss](https://whyy.org/articles/vineland-data-center-noise-lawsuit/)
in November and refused to strike the class claims. The attorney in that
case told WHYY about 1,000 residents within 1.5 miles could be eligible.

So there are now two proposed classes with different lawyers, different
defendants and different boundaries. The reporting we read does not say how
the two cases will be coordinated, and we are not going to guess.

## What the filing does and does not change

**The boundaries, not the radius, define the class.** The federal class is
defined by named roads and water bodies. "Three miles" is a lawyer's shorthand.

**The record residents built is in the complaint.** It cites a March 2026
county health department noise citation, more than 100 noise complaints, the
Vineland Environmental Commission's written comments, and Planning Board
minutes from June 2024 in which the board was told that data centers "almost
have no noise to them at all."

**A lawsuit is slow.** Nothing in this filing changes what the generators
are allowed to do this week. That still sits with DEP.

We will update this post when the defendants respond.

**See also:** the [Vineland community briefing](/communities/vineland-nj.html),
the [DataOne / Nebius Vineland project dossier](/projects/microsoft-nebius-new-jersey.html),
our earlier read of [the DEP fine order](/blog/vineland-dataone-fine-order-2026),
and the [New Jersey state page](/states/new-jersey.html).
""",
    },
    {
        "id": "south-park-city-endings-data-center-finale-2026",
        "art": "media",
        "section": "stories",
        "title": "South Park Ended Its Season on a Secret Data Center Deal. The Town Got Its Power Back and Nothing Else.",
        "seo_title": "South Park Data Center Episode: What It Gets Right",
        "date": _dt.date(2026, 11, 29),
        "author": "GridWatch AI",
        "tags": ["South Park", "media", "public opinion", "Colorado", "Nashville",
                 "secret deals", "moratorium", "polling"],
        "summary": "South Park's season finale, \"City Endings,\" aired November 25 and closed a data center storyline the show opened in September: blackouts, a mayor's secret deal with billionaires, and a scapegoat. The ending is the useful part. The deal is exposed and the town settles for having the lights back on. Here is what the episode gets right, what it exaggerates, and what real towns have won that South Park did not.",
        "body": """
South Park's season finale aired on Comedy Central on Wednesday, November 25.
It is called "City Endings," and the
[official synopsis](https://southpark.cc.com/news/nv7o3y/city-endings) says
only that mysterious power outages hit the town, residents fear a Chinese
cyberattack, and the boys have to work out what is really happening.

What is really happening is data centers. This is the second time in a
six-episode season the show has built an episode around them, and the finale
is the sharper of the two. In towns facing a zoning vote, the plot will feel
familiar.

A note on sourcing: this post describes the episode from published recaps
and the official synopsis, not from a transcript. Where the recaps differ, we
say so.

## What happens in the episode

According to
[SoapCentral's recap](https://www.soapcentral.com/shows/south-park-season-29-ending-breakdown-kenny-s-resurrection-gang-unravel-ai-data-center-conspiracy),
the town is absorbed in a new video game when the power starts cutting out.
Residents first blame the mayor. Then a crowd decides the outages are a
foreign cyberattack and turns on a local business owner, and officials go
along with it.

The actual cause, in the recap's telling, is that the mayor and the
government made a deal with a group of billionaires to build AI data centers
in town, and those data centers are using much of the town's power. The boys
find out, walk into City Hall and expose the deal in front of everyone. The
mayor admits to taking bribes and looking the other way. She also argues the
data centers still have to be built, because of an AI race with China. One
resident points out that the whole town shares the blame.

Then it ends. The
[Wikipedia episode summary](https://en.wikipedia.org/wiki/South_Park_season_29)
(user-edited, so treat it as a recap and not a record) describes a second
deal: the billionaires supply the town's power, and in exchange the
scapegoat is banished. Power comes back and everyone returns to the game.
Neither recap says the data centers stop. SoapCentral's account of the
mayor's speech suggests they do not.

So the secret deal is exposed, nobody loses office in either recap, the
person who was wrongly blamed is the one who pays, and the town's whole
settlement is getting back the electricity it had before.

## The first episode: data centers in the backyard

The storyline started on September 30 with the season's second episode,
"Billionaire Weenietown." A synopsis
[shared with Forbes](https://www.yahoo.com/entertainment/tv/articles/south-park-target-stupid-billionaires-174635331.html)
said Butters is unhappy about the data centers billionaires are building in
residents' backyards.
[IGN's review](https://www.yahoo.com/entertainment/tv/articles/south-park-season-29-episode-155251576.html)
describes a power-hungry data center going up in his yard, and notes that the
show mocks tech billionaires as a type without putting any real one on
screen. [Bubbleblabber's review](https://www.bubbleblabber.com/2026/10/review-south-park-billionaire-weenietown/)
says an exterminator diagnoses the town's problem as a new strain of
billionaire, and that Butters solves it by shipping them to Nashville.

That is the oldest move in siting politics, played as a joke: the problem is
not solved, it is sent to somebody else's town.

## What the show gets right

**The mood.** South Park did not invent this anger. A
[Pew Research Center survey](https://www.pewresearch.org/short-reads/2026/09/22/americans-views-of-data-centers-have-turned-more-negative/)
of 10,548 U.S. adults, published eight days before the first episode, found
60% would be not too or not at all comfortable with a new data center
operating in their area. The share calling data centers mostly bad for home
energy costs rose from 38% in January to 50%, and the share calling them
mostly bad for nearby residents' quality of life rose from 30% to 49%.

A separate
[NBC News Decision Desk poll](https://www.nbcnewyork.com/news/national-international/trump-data-centers-voters-key-midterm-races/),
which asked a different question, found 69% opposed to AI data centers being
built in their local area, including a majority of Republicans. These are two
polls with two wordings, and the numbers should not be added together or
swapped.

**The argument officials make.** The mayor's defense, that the buildout has
to happen regardless of what it costs the town, has a real counterpart. The
same NBC report quotes a Truth Social post from President Trump at the end of
August saying communities would only refuse data centers if they wanted to
end up "backwards and poor."

**The deal nobody saw.** The plot runs on an agreement made before residents
knew there was anything to agree to. That part is not satire. Three days ago
we wrote about a Virginia judge who
[halted a Google project](botetourt-google-foia-ruling-walk-on-vote-2026)
over a vote the county never described on its agenda.

## What the show exaggerates

The episode's version of the harm is a town-wide blackout caused directly by
the data centers. That is a cartoon. The Pew numbers above measure what
people believe about costs and quality of life, not what a specific project
has done to a specific grid. That evidence sits in a utility's own filings
and a project's own load request. Our
[permit paper trail](/projects) shows where those records live for each
project we track.

## What real towns won that South Park did not

The show is set in Colorado, and real Colorado has not settled for getting
the lights back. Our [moratorium tracker](/moratoriums) currently lists 19
Colorado localities: 13 with a pause or ban in effect, 5 proposed and 1
rejected. A few of them:

- **Boulder County** put a six-month moratorium in place on June 2, and on
  November 10 its commissioners approved a
  [Land Use Code amendment](https://bouldercounty.gov/property-and-land/land-use/planning/land-use-code-update/dc-26-0003/)
  that prohibits data centers over 50 kW of IT energy. It applies to the
  unincorporated county, not to cities such as Boulder or Longmont. See the
  [Boulder County briefing](/communities/boulder-county-co.html).
- **Lochbuie** voted 6-1 in July for a
  [five-year moratorium](https://www.rmpbs.org/news/government/lochbuie-approves-five-year-data-center-moratorium),
  which Rocky Mountain PBS reported was the longest active one in the state
  at the time. No developer had approached the town; the mayor said she
  wanted the pause in place before one did. See the
  [Lochbuie briefing](/communities/lochbuie-co.html).
- **Aurora** is the messier case, which we covered
  [yesterday](aurora-colorado-moratorium-trident-vantage-2026).

Nationally the tracker holds 889 rows, 706 of them currently in effect across
47 states. The full Colorado picture is on the
[Colorado state page](/states/colorado.html).

## And the real Nashville

The town the billionaires were shipped to has its own fight. Nashville's
Metro Council passed data center regulations and a permit moratorium in July,
with an amendment
[holding the pause to December 1](https://nashvillebanner.com/2026/07/21/nashville-data-center-regulations-moratorium/).
That date is Tuesday. What replaces the pause is the open question, and the
[Nashville briefing](/communities/nashville-tn.html) tracks it.

## The ending

In the episode, the town learns everything and changes nothing. The exposure
is the climax, and then the people in the room accept the first offer that
ends the inconvenience.

For a real town, finding out about the deal is usually where the public
part of the process starts, not where it ends.

*Sources: [South Park Studios](https://southpark.cc.com/news/nv7o3y/city-endings);
[SoapCentral](https://www.soapcentral.com/shows/south-park-season-29-ending-breakdown-kenny-s-resurrection-gang-unravel-ai-data-center-conspiracy);
[Wikipedia](https://en.wikipedia.org/wiki/South_Park_season_29);
[IGN via Yahoo](https://www.yahoo.com/entertainment/tv/articles/south-park-season-29-episode-155251576.html);
[Bubbleblabber](https://www.bubbleblabber.com/2026/10/review-south-park-billionaire-weenietown/);
[Forbes via Yahoo](https://www.yahoo.com/entertainment/tv/articles/south-park-target-stupid-billionaires-174635331.html);
[Pew Research Center](https://www.pewresearch.org/short-reads/2026/09/22/americans-views-of-data-centers-have-turned-more-negative/);
[NBC News](https://www.nbcnewyork.com/news/national-international/trump-data-centers-voters-key-midterm-races/)*
""",
    },
    {
        "id": "madison-wisconsin-data-center-size-cap-moratorium-ends-2026",
        "art": "moratorium",
        "section": "stories",
        "title": (
            "Madison's Data Center Moratorium Ends January 24. The City's "
            "Replacement Is a 75,000-Square-Foot Cap."
        ),
        "seo_title": "Madison Data Center Ban: A 75,000-Square-Foot Cap",
        "date": _dt.date(2026, 11, 29),
        "author": "GridWatch AI",
        "tags": ["Wisconsin", "Madison", "moratorium", "zoning", "hyperscale",
                 "size cap", "noise", "local authority"],
        "summary": (
            "Madison, Wisconsin is not extending its one-year data center "
            "moratorium. It has introduced a zoning ordinance that caps any "
            "data center at 75,000 square feet, which is how the city bans "
            "hyperscale campuses without naming AI. The ordinance is proposed, "
            "not passed, and the council vote is scheduled 12 days before the "
            "pause runs out."
        ),
        "body": """
Madison, Wisconsin's one-year pause on new data centers expires on January 24,
2027. The city is not asking for more time. On November 24 it introduced a
permanent zoning ordinance to replace the pause, and the Plan Commission takes
its first look on Monday, November 30.

Local coverage has called it a hyperscale ban, and the city uses that word
too. What the ordinance actually contains is a size limit. That difference
matters for any town partway through its own moratorium that has to decide
what comes after it.

Nothing here is law yet. The ordinance has been introduced and referred to
committees. The city's own page says the text
[may change](https://www.cityofmadison.com/dpced/about/temporary-data-center-moratorium-and-proposed-restrictions)
if amendments are approved along the way.

## How the ban works

The
[proposed ordinance](https://madison.legistar.com/View.ashx?M=F&ID=16157198&GUID=06E2F543-9ABD-4BBA-95E6-5516B5BC9733)
never defines "hyperscale." It defines a data center as an establishment "up
to 75,000 square feet of floor area" used to store, process and transmit
digital data. Anything larger falls outside the definition, and the drafter's
analysis states the result plainly: "Data centers larger than 75,000 square
feet in floor area are not allowed in the City of Madison."

The [Planning Division staff report](https://madison.legistar.com/View.ashx?M=F&ID=16157204&GUID=A4968893-6278-49AC-859C-876DF0A4203B)
dated November 19 adds that the upper limit "is fixed and there are no
mechanisms to request larger data centers." Planned Development zoning, the
usual route for a project that does not fit the code, cannot be used to exceed
the cap or to alter the other rules.

Below the cap, the ordinance sorts data centers into three sizes:

- **Under 10,000 square feet:** allowed in mixed-use, commercial, downtown,
  urban and employment districts, plus the airport and campus-institutional
  districts.
- **10,000 to 50,000 square feet:** allowed only in employment districts
  (except Traditional Employment) and the campus-institutional district.
- **50,000 to 75,000 square feet:** allowed only in the two industrial
  districts and the airport district, with a 500-foot buffer from districts
  zoned for housing and a 300-foot buffer from most other non-industrial
  districts.

No data center of any size is allowed in a residential district. The cap
applies per lot, not per building, so two buildings on one parcel cannot add
up to more than the limit.

Two more rules do the work of banning campuses. A data center building over
10,000 square feet cannot sit within 1,000 feet of a parcel occupied by
another one that size. And any data center over 10,000 square feet must file a
Noise Mitigation Plan showing it will meet the city's existing noise ordinance,
and must enclose its mechanical equipment and emergency generators in solid
walls. A separate ordinance would raise fines for noise violations.

## Why a size limit and not an AI ban

Because size is what a Wisconsin city is allowed to regulate. Madison's FAQ
lists what municipalities in the state can control: land uses within a zoning
district, building size, lot size, lot coverage and setbacks. It then lists
what they cannot: water usage, energy usage, energy sources, energy rates and
state building code requirements.

The same page answers the question many residents ask first. Can the city ban
data centers that support AI specifically? No. The zoning code "cannot
differentiate between data centers used to support AI models and data centers
used for other purposes."

So the city is using floor area as a stand-in. Planning Director Meagan Tuttle
told the Plan Commission that size "is a proxy,"
[according to the Cap Times](https://captimes.com/news/government/6-key-questions-madison-planners-face-about-regulating-data-centers/article_701bc191-9386-467e-9e24-37a8dd7bd4fa.html).
The Cap Times also reported her explanation of why the city did not simply
ban data centers outright: zoning that singles out one type of business, when
it operates much like others already allowed, risks a legal challenge under
state law.

For scale, the same report puts the data center under construction in Port
Washington, Wisconsin at 2.5 million square feet. Madison's cap is 3 percent
of that.

## The cap moved because residents pushed

The draft framework staff presented in the fall set the maximum at 100,000
square feet with a 300-foot residential buffer. After a public meeting in
October where, the Cap Times reported, registrations exceeded capacity and
residents asked around 70 questions, the staff report records three changes:

- the maximum dropped from 100,000 to 75,000 square feet;
- the buffer from housing districts for the largest tier rose from 300 to 500
  feet;
- a 300-foot buffer was added from other non-industrial districts.

The staff report is candid about where this leads. The changes "would
significantly limit" where a 50,000-to-75,000-square-foot data center could
go, and it warns that tightening either number further "may effectively
prohibit data centers larger than 50,000 sq. ft. in the city." Staff suggest
that if policymakers want stricter rules, they should consider whether to
allow that tier at all.

## Why Madison is not just extending the pause

Residents in many towns ask for exactly that. Madison's answer is that it
legally cannot do so for long. The city FAQ says the Common Council may
approve "a short extension in order to complete specific objectives," but the
moratorium "cannot be used to indefinitely prevent development and cannot be
used to wait for other entities, like the state, to create rules for data
centers."

That is the city's reading of Wisconsin law, not a universal rule; other
states set their own limits. But the logic applies widely. A
moratorium buys time to write rules. If the time runs out and no rules exist,
the old code comes back. In Madison's case the city says that would mean
"almost any type of data center development could be allowed" in business
areas "with very few controls in place."

There is no project waiting behind the pause. The city says there are no
active proposals and no applications. Staff identified roughly 10 properties
in Madison with a data center component, three of them with a data center as
the principal use, and the staff report puts the ones operating today at about
1,200 to 17,000 square feet. All would be permitted under the new rules.

## What the ordinance does not do

It does not touch water or electricity. Those are outside city authority, and
the mayor said as much. In a statement
[reported by WMTV](https://www.wmtv15news.com/2026/11/25/madison-moves-toward-hyperscale-data-center-ban-advocates-call-statewide-protections/),
Mayor Satya Rhodes-Conway, who sponsored the ordinance with Alder Derek Field,
urged state lawmakers to pass data center regulation so local governments have
more tools. Clean Wisconsin told the station it wants a statewide pause on AI
data center development until protections are in place, and argued that
city-by-city rules cannot address power demand that crosses city limits.

It also does not bind the neighbors. A campus built just outside Madison would
draw on the same regional grid. The Cap Times notes that Dane County and Sun
Prairie have their own moratoriums.

## The schedule

From the city's page, confirmed by
[WKOW](https://www.wkow.com/news/top-stories/proposed-madison-ordinance-targets-data-centers-over-environmental-concerns/article_f4139e14-3f32-4938-936a-f30d10e9c332.html):

1. **November 30, 2026:** Plan Commission, first review
2. **December 16, 2026:** Business and Economic Resources Committee
3. **December 21, 2026:** Sustainable Madison Committee
4. **January 11, 2027:** Plan Commission, second review
5. **January 12, 2027:** Common Council

WMTV reports January 12 is the last scheduled council meeting before the
moratorium expires on January 24. Every committee takes written comment by
email, and the city says attendance is not required to submit one.

## What stands out in the drafting

Madison published two lists up front: what a Wisconsin municipality can
regulate under state law and what it cannot. Putting the size limit inside
the definition of the use, and barring planned-development zoning from
exceeding it, closes the two routes a large project would normally try. The
timing is tight: the final vote is scheduled 12 days before the pause ends,
and if the pause expires before the replacement passes, the old code comes
back.

## See also

- [Madison community briefing](/communities/madison-wi.html): who decides,
  when they meet, and how to comment.
- [Moratorium tracker](/moratoriums.html): every pause and ban we track, with
  expiry dates.
- [Wisconsin state page](/states/wisconsin.html): projects, moratoriums and
  utility regulators in the state.
- [Three Southern Cities Let Their Data Center Moratoriums End. Here Is What They Wrote Instead.](/blog/when-the-moratorium-ends-augusta-birmingham-roswell-2026)
""",
    },
    {
        "id": "aurora-colorado-moratorium-trident-vantage-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Aurora, Colorado Passed a Partial Data Center Pause. The Developer Had Already Walked Away From the Site Residents Fought.",
        "seo_title": "Aurora, CO Data Center Moratorium and Trident Exit",
        "date": _dt.date(2026, 11, 28),
        "author": "GridWatch AI",
        "tags": ["Aurora", "Colorado", "moratorium", "Vantage", "Trident", "tax incentives"],
        "summary": "On Nov. 23 Aurora's council unanimously passed a moratorium covering only part of the city, hours after Vantage said it would drop the Trident site. The moratorium exempts applications already accepted, and a separate tax-incentive ban does not touch existing deals worth up to about $83 million.",
        "body": """On the evening of Monday, Nov. 23, the Aurora, Colorado city council voted unanimously for a temporary data center moratorium. Earlier the same evening, Vantage Data Centers said it would no longer pursue the site for its proposed Trident campus, the project that had drawn months of opposition from nearby neighborhoods. Both facts matter, and they are easy to run together. The moratorium did not stop Trident. Vantage's decision did.

Everything below comes from the reporting listed at the end of this post. Where outlets disagree, the post says so.

## What the council passed

The moratorium prohibits data centers "west and south of the intersection of Powhaton Road and Interstate 70," according to [Sentinel Colorado](https://sentinelcolorado.com/metro/aurora-city-council-passes-data-center-moratorium-through-september-2027/). [Mile High CRE](https://milehighcre.com/aurora-city-council-approves-data-center-moratorium/) gives the same boundary and identifies the measure as Resolution R2026-146. It says the moratorium bars the acceptance, processing and approval of new data center applications in that area. [Denver7](https://www.denver7.com/news/local-news/vantage-drops-plans-for-data-center-after-community-concerns) quotes the boundary with a different road, "Aerotropolis Parkway," so the adopted text is the authority on the specific intersection.

Three limits apply:

- **It is partial.** Sentinel reports that Mayor Mike Coffman described it as a compromise that leaves out the vacant land on the east side of the city. The [Denver Gazette](https://www.denvergazette.com/2026/11/23/vantage-drops-aurora-location-for-trident-data-center/) quotes Coffman as excluding vacant land north of I-70 and east of Powhaton Road, which it describes as far from residential areas. Denver7's lede, by contrast, calls it a moratorium "within city limits." The other outlets describe a limited area.
- **Applications already accepted are exempt.** Sentinel says this "includes Trident," and Mile High CRE confirms that previously accepted applications are exempt.
- **It can end early.** Sentinel and Mile High CRE both give Sept. 30, 2027 as the outer date. Sentinel says the pause could end sooner, once council decides appropriate rules are in place. Mile High CRE words it as "whichever comes first."

Councilmember Curtis Gardner was excused from the vote, per Sentinel. This was the third council vote on a moratorium since August. According to the Gazette, council voted one down in August and rejected an indefinite one in October.

## What Vantage said, and when

The Gazette reports that City Attorney Pete Schulte announced Vantage's decision early in the meeting, and that Vantage had not yet found an alternative site. The company's statement, attributed by Sentinel and others to Misty Allen, Vantage's vice president of public policy for North America, reads in part: "While we will no longer pursue the current site for our proposed campus, Vantage remains committed to being a responsible long-term partner in the state."

Per the Gazette, Vantage had asked council in late October for at least 90 days to find another site and for the city to hold off on new data center rules. The Gazette also reports that council had advanced a resolution in a study session urging Vantage to move Trident, and that Vantage's announcement came before the formal vote. Outlets disagree on what happened to that resolution afterward. Sentinel says it was pulled from the agenda. Mile High CRE says it was postponed and returns on Dec. 7. Nothing in the coverage we read settles which is right.

The reporting does not agree on how large the project was. The Gazette describes two stories and 1.5 million square feet on 108 acres, at the northwest corner of E-470 and East 48th Avenue. Mile High CRE gives about 860,000 square feet on 108 acres in two buildings. [Newsweek](https://www.newsweek.com/colorado-aurora-data-center-moratorium-trident-12762912) gives about 861,866 square feet, and Denver7 says nearly 900,000. None of the pages we read gives a megawatt figure.

Vantage's statement, as Denver7 reproduces it, also cites more than 3,000 construction jobs and 30 to 50 permanent jobs. Those are the company's figures. Sentinel quotes a labor union representative, Chaz Tedesco, who opposed the pause: "Aurora should not have to choose between protecting neighborhoods and supporting jobs."

## The tax incentive ban

Separately on Nov. 23, council voted unanimously on a ban on future sales and use tax incentives for data centers, per [Sentinel Colorado](https://sentinelcolorado.com/metro/aurora-city-council-passes-data-center-moratorium-through-september-2027/). It ends the practice of remitting sales or use tax back to data centers in exchange for jobs, but it does not apply to existing agreements. Sentinel's [earlier report on the ban](https://sentinelcolorado.com/metro/aurora-data-center-tax-incentive-ban-advances-amid-another-failed-push-for-a-moratorium/) says the city has already committed to four incentive agreements with a maximum total rebate of about $83 million, and that one of them, for Trident, could receive up to $39 million. Sentinel adds that the ban needs one more vote before it takes effect.

Vantage has dropped the site, but nothing in the coverage says the Trident incentive agreement is void or what happens to it. We found no reporting on that, so we are not claiming either way. Councilmember Coombs called the ban "performative" but voted for it, per Sentinel.

## What comes next

Sentinel reports that council is working on development code changes. One proposal would prohibit data centers within 750 feet of residentially zoned areas and make them a conditional use between 750 feet and a half-mile, along with a noise study requirement. Councilmember Amy Wiles is exploring rules on vibration, low-frequency noise and community benefit agreements, and Councilmember Lawson said state legislation is likely. These are proposals under discussion, not adopted rules.

Quotes from the meeting show the council is not of one mind on the goal. Coffman said, per Sentinel, "I'm just grateful that the nightmare is over with and that you prevailed." Councilmember Hancock said "data centers are here to stay" and that she is not in favor of the word moratorium. Councilmember Jackson said residents "don't want data centers in Aurora, period," and voted yes because the votes were not there for a total ban.

## What the moratorium does and does not cover

1. **The map.** A partial moratorium covers only the area it names. Aurora's covers the south and west, and the exclusion is vacant land in the east.
2. **What is grandfathered.** Accepted applications are exempt. Trident was in that exempt group, and it left anyway. The moratorium gave residents no legal lever on it.
3. **Existing incentive agreements.** A ban on new incentives leaves signed deals alone. The $83 million figure is a ceiling on agreements already made.
4. **The rulebook.** The pause lasts until the code is rewritten, so the setback distance and noise standards are where the outcome is decided.
5. **The site is not resolved.** Vantage said it is still looking for an alternative location. The Gazette said it had found none yet.

## Sources read

[Sentinel Colorado](https://sentinelcolorado.com/metro/aurora-city-council-passes-data-center-moratorium-through-september-2027/), [Denver Gazette](https://www.denvergazette.com/2026/11/23/vantage-drops-aurora-location-for-trident-data-center/), [Denver7](https://www.denver7.com/news/local-news/vantage-drops-plans-for-data-center-after-community-concerns), [Mile High CRE](https://milehighcre.com/aurora-city-council-approves-data-center-moratorium/), [Newsweek](https://www.newsweek.com/colorado-aurora-data-center-moratorium-trident-12762912). We did not obtain the resolution text itself; the council's own record is the authority on the boundary and the end date.

**See also:** the [Aurora, CO community briefing](/communities/aurora-co.html), the [Colorado state page](/states/colorado.html), and the [moratorium tracker](/moratoriums.html).
""",
    },
    {
        "id": "botetourt-google-foia-ruling-walk-on-vote-2026",
        "art": "oversight",
        "section": "stories",
        "title": (
            "A Judge Stopped Google's Virginia Data Center Over a Vote the "
            "County Never Described. The Project Is Not Dead."
        ),
        "seo_title": "Judge Halts Google's Botetourt Data Center Over FOIA Vote",
        "date": _dt.date(2026, 11, 26),
        "author": "GridWatch AI",
        "tags": ["Virginia", "Botetourt County", "Google", "open meetings",
                 "FOIA", "lawsuits", "performance agreement", "accountability"],
        "summary": (
            "A Virginia circuit judge voided Botetourt County's 2025 deal with "
            "Google and ordered construction stopped, because supervisors voted on "
            "it after a closed session without saying what it was. The county can "
            "hold a proper hearing and vote again. Here is what the ruling says, "
            "and what it does not."
        ),
        "body": """
On Monday, November 23, a circuit judge in Botetourt County, Virginia ordered
construction to stop on Google's data center campus at the Botetourt Center at
Greenfield. He did not rule that the project is bad for the county, uses too
much water, or violates zoning. He ruled that the Board of Supervisors never
told the public what it was voting on.

That is a narrower ruling than the headlines suggest. It turns on process,
not on the project's merits: whether the board followed the state's
open-meetings law.

## What the judge ruled

Substitute Judge Michael Doucette found that the board violated the Virginia
Freedom of Information Act at its June 24, 2025 meeting, when it approved a
performance agreement with Helio Capital LLC, the Google affiliate behind the
project. According to
[Cardinal News](https://cardinalnews.org/2026/11/23/judge-halts-google-data-center-construction-in-botetourt-county-orders-public-hearing/),
which reported from the written ruling, the order does three things:

- It rescinds every action the county has taken on the project since that
  meeting.
- It bars further action under the agreement.
  [Virginia Business](https://virginiabusiness.com/judge-blocks-google-3b-data-center-campus-in-botetourt/)
  reports the injunction forbids Helio Capital, and anyone acting on its
  behalf, from doing construction on the campus.
- It tells the board how to fix the problem: hold a public hearing that
  "conforms to" the state's open-meetings law, then vote.

The judge took the request for attorney fees under advisement and declined to
order the county to follow the law in future, writing that if it does not,
"the result will be the same as today."

## What happened at the 2025 meeting

The facts were not really in dispute. Cardinal News reports that the county's
lawyer did not contest them and argued instead that the county had done enough.

As the two outlets describe the record: the board went into closed session on
a motion that cited economic development in the Amsterdam District, where the
industrial park sits. The motion did not mention a performance agreement or a
data center. The closed session ran well over an hour. When the board came
back into public session, the chair called up "walk-on item number one," asked
whether anyone had questions about the performance agreement resolution, and
the board voted 5-0 with no discussion. The item had not been on the published
agenda.

The public announcement that the buyer was Google came later the same day,
after a recess, at about 5:03 p.m. The county argued that this later
announcement satisfied the law. The judge called that a "tortured reading of
the statute." Virginia Business quotes him from the bench: "I have a
fundamental disagreement about whether you can disclose 3.5 hours after the
vote."

The county's lawyer described the problems as "technical violations" and said
"magic words" were not used. The judge's answer, as quoted by Cardinal News,
is the core of the ruling: the act "is a technical and strictly procedural
act," so "'magic words' must be used and 'technical violations' are not
excused."

## The statute he applied

The rule is one sentence in the Code of Virginia.
[Section 2.2-3711(B)](https://law.lis.virginia.gov/vacode/title2.2/chapter37/section2.2-3711/)
says that nothing "adopted, passed or agreed to in a closed meeting shall
become effective" unless the public body reconvenes in open meeting and votes
on a resolution "that shall have its substance reasonably identified in the
open meeting."

The judge found that "walk-on item number one" did not identify anything, and
concluded the board's action "never became effective." Cardinal News reports
he relied on a 2023 Virginia Supreme Court decision that voided Fairfax
County's rewritten zoning ordinance over an open-meetings violation.

Two neighboring sections also bear on open-meetings cases in Virginia.
[Section 2.2-3712(A)](https://law.lis.virginia.gov/vacode/title2.2/chapter37/section2.2-3712/)
requires the motion to enter closed session to identify the subject matter,
state the purpose, and cite the exemption, and says a general reference is not
enough.
[Section 2.2-3713](https://law.lis.virginia.gov/vacode/title2.2/chapter37/section2.2-3713/)
lets any person denied rights under the act petition for an injunction, says a
single violation is enough to invoke the remedy, calls for a hearing within
seven days, and entitles a petitioner who substantially prevails to costs and
attorney fees unless special circumstances make that unjust.

The speed is real. Robert Dallas, a retired anesthesiologist who lives about
half a mile from the site,
[filed on November 2](https://cardinalnews.org/2026/11/02/lawsuit-claims-botetourt-countys-data-center-agreement-with-google-is-invalid/).
The judge
[refused to dismiss the case on November 10](https://cardinalnews.org/2026/11/11/lawsuit-over-botetourt-county-data-center-project-can-move-forward-judge-rules/)
and ruled on November 23. That is three weeks from filing to an order halting
a project Virginia Business values at $3 billion.

## What the ruling does not do

It does not kill the project. Every source that covered the ruling says the
same thing: the county can hold a compliant public hearing and vote again, and
the result may be identical. It can also appeal. The county's statement
said it was "evaluating its options," and Google told
[WSLS](https://www.wsls.com/news/local/2026/11/24/google-data-center-lawsuit-ruling/)
it was evaluating the ruling.

It does not make the site go quiet overnight. Board chair Mac Scothorn said
Tuesday that construction activity would be minimal through the holidays and
limited to keeping the site in compliance with its permits.
[The Roanoke Rambler](https://www.roanokerambler.com/a-judge-stopped-googles-botetourt-data-center/)
reports a county spokesman said wind-down activity could continue for several
days, possibly a week.

It does not settle the money. Google paid about $14.06 million for the 312
acres and pledged $4 million for county projects. Testimony showed $2.5
million of that pledge has already been transferred and spent on things like
ambulances and fire trucks. Lawyers for the county and Helio argued that this,
and grading that began in September, made the suit too late. The judge was not
persuaded, but nobody has said what happens to money already spent under an
agreement a court now says never took effect. The Rambler reports the board
pulled two agenda items on Tuesday that depended on Google funds.

It does not bind other courts. This is one circuit judge's ruling. Megan Rhyne
of the Virginia Coalition for Open Government told Virginia Business it is
uncommon for a judge to invalidate a public body's action over a FOIA
violation, and that it is too early to know the wider effect.

And the board that votes next is not the board that voted in 2025. Two of the
five supervisors from that meeting are gone, replaced by members elected a few
months after the deal was announced.

## Beyond Virginia

This ruling applies Virginia law. Every state has its own open-meetings act,
with its own notice rules, deadlines and remedies, and a violation that
voids a vote in Virginia may not void one elsewhere. What decided Botetourt
was the public paper trail of the approval meeting: whether the item was on
the published agenda, what the motion to enter closed session said, whether
anyone stated what the resolution was when the board reconvened, and when
the public was told. In Botetourt, residents had been saying for more than a
year that the process was wrong. What changed the outcome was the specific
sentence in the statute that the meeting did not satisfy.

## See also

- [Google Botetourt project dossier](/projects/google-botetourt-greenfield-va.html):
  the timeline, permits and public records for this site.
- [Botetourt County community briefing](/communities/botetourt-county-va.html):
  who sits on the board, when it meets, and how to comment.
- [Virginia state page](/states/virginia.html): every tracked project and
  moratorium in the state.
- [Developers Are Suing Towns That Ban Data Centers. Here Is What the Cases Say.](/blog/data-center-developer-lawsuits-moratorium-bans-2026):
  the lawsuits running in the other direction.
- [Loudoun County Did Not Pause Data Centers. It Voted to Draft a Pause.](/blog/loudoun-pause-vote-2026):
  another Virginia case where the procedural detail was the whole story.
""",
    },
    {
        "id": "week-in-review-2026-11-22",
        "art": "review",
        "section": "stories",
        "title": (
            "Week in Review: Loudoun County Pauses Data Centers for a Year, "
            "Minneapolis's New Rules Die in a Failed Veto Override, and a "
            "New York Town's Ban Hits a Legal Snag"
        ),
        "seo_title": "Loudoun County pause, Minneapolis veto: week in review",
        "date": _dt.date(2026, 11, 22),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Virginia", "Minnesota",
                 "California", "New York", "Pennsylvania", "Georgia",
                 "Oregon", "community", "veto", "CBA"],
        "summary": (
            "The country's largest data center market, Loudoun County, "
            "Virginia, paused new approvals for 12 months this week — and "
            "half a dozen other local governments landed in just as many "
            "different places on the same spectrum. Minneapolis's new data "
            "center ordinance "
            "died when the council fell short of the votes to override a "
            "mayoral veto; Rochester, Minnesota banned data centers "
            "outright with a 5-1 vote; San Francisco extended its own "
            "moratorium for the second time; a New York town's 3-2 vote to "
            "ban data centers may not survive a landowner protest petition; "
            "and Olyphant, Pennsylvania took a $101 million settlement "
            "instead of a fight. Plus: Effingham County, Georgia approved "
            "OpenAI's site plan while punting its moratorium decision to "
            "January, and Hillsboro, Oregon renewed its pause for a third "
            "time."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days, what they mean
for communities. This week's roundup
runs from the country's single largest concentration of data centers to a
town of about 11,000 people outside Scranton, and it shows the full range of
ways a local government can respond to a project it didn't ask for.

---

### 1. Loudoun County, Virginia — the data center capital of the world pauses for a year

**What happened:** The Loudoun County Board of Supervisors voted to pause
new data center and electrical substation applications for up to 12
months — the maximum a Virginia locality is allowed — in a vote on Nov. 17,
according to [Data Center Dynamics](https://www.datacenterdynamics.com/)
and [FOX 5 DC](https://www.fox5dc.com/). The county's own
[announcement](https://www.loudoun.gov/) reports the vote at 7-1-1, with
Supervisor Kristen Umstattd of Leesburg opposed and Supervisor Caleb
Kershner of Catoctin abstaining. [Virginia Mercury](https://virginiamercury.com/)
and [Commercial Observer](https://commercialobserver.com/) both noted the
pause is retroactive to Sept. 15, and that the county has 33 active
applications already in its pipeline that the pause does not touch.

**Why it matters:** Loudoun County is "Data Center Alley" — the single
largest concentration of data centers on the planet, and the place every
other county's debate eventually gets compared to. A year-long pause there
is a different kind of signal than the same pause in a town most people
have never heard of.

**Context: a "pause" and a "moratorium" aren't always the same
legal tool, and the difference can decide what a county is allowed to do.**
Virginia Mercury reported that the Loudoun County Attorney's Office had
already determined the Board does not have the legal authority to halt
*by-right administrative* applications — only the newer category of
applications that require a legislative vote. That is why county
officials are careful to call this a "pause" on legislative applications
rather than a blanket moratorium: it is the broadest tool state law
actually gives them, not the broadest tool they might want. What one
locality can pause depends on what its own state's enabling law allows.
See the [Virginia state page](/states/virginia.html) and the
[moratorium tracker](/moratoriums.html).

*Sources: [Data Center Dynamics, Nov 17](https://www.datacenterdynamics.com/);
[FOX 5 DC, Nov 17](https://www.fox5dc.com/);
[Virginia Mercury, Nov 20](https://virginiamercury.com/);
[Commercial Observer, Nov 18](https://commercialobserver.com/)*

---

### 2. Minnesota, two cities, two outcomes: Minneapolis's rules die in a failed veto override, Rochester bans first

**What happened:** Minneapolis Mayor Jacob Frey vetoed the City Council's
new data center ordinance on Nov. 19, and the council's attempt to override
that veto failed 7-5 — two votes short of the nine required — at a special
meeting on Nov. 20, according to
[MPR News](https://www.mprnews.org/),
[Axios Twin Cities](https://www.axios.com/) and
[FOX 9 Minneapolis-St. Paul](https://www.fox9.com/). The council had passed
the ordinance 7-6 the week before; Frey objected to a last-minute amendment
requiring case-by-case council approval of every new data center, calling
it a "de facto ban." With the city's temporary moratorium also expiring
that weekend, [MPR News](https://www.mprnews.org/) reported Minneapolis now
has no data center regulations on size, noise, energy or water use at all,
while the Planning Commission starts over with a public hearing set for
Dec. 14 and a council vote for Dec. 17. A hundred miles south,
[KTTC](https://www.kttc.com/) reported the Rochester City Council passed
its own one-year moratorium on a 5-1 vote on Nov. 17, even though city
staff told the council there are no pending data center applications to
pause.

**Why it matters:** We covered Minneapolis's push for standing rules
instead of an outright ban two weeks ago in
[our last Week in Review](/blog/week-in-review-2026-11-15) — this week is
what happened after the council actually tried to pass them. The ordinance
is dead, not paused: Minneapolis will spend the next month with zero data
center rules in place while a new draft works through the planning
process.

**Context: the override number is fixed before the vote.**
A council that passes something on a narrow 7-6 margin has, by definition,
not secured the votes to survive a mayoral veto if most charters require a
two-thirds majority to override one — Minneapolis needed nine of thirteen.
A one- or two-vote margin on a data center ordinance shows whether a veto
is survivable before the mayor ever uses one. Rochester took the simpler, blunter path — a
pause needs only a majority, which is why it passed with no project even
on file yet. See the [Minnesota state page](/states/minnesota.html) and
the [moratorium tracker](/moratoriums.html).

*Sources: [MPR News, Nov 19 & Nov 20](https://www.mprnews.org/);
[Axios Twin Cities, Nov 19](https://www.axios.com/);
[FOX 9 Minneapolis-St. Paul, Nov 20](https://www.fox9.com/);
[KTTC, Nov 16 & Nov 17](https://www.kttc.com/)*

---

### 3. San Francisco extends its data center moratorium again — because its own report found gaps

**What happened:** The San Francisco Board of Supervisors voted on Nov. 17
to extend the city's data center moratorium roughly another 10 and a half
months, to around September 2027, according to
[SFist](https://sfist.com/) and the
[San Francisco Standard](https://sfstandard.com/). Both outlets reported
the vote was unanimous except for Supervisor Connie Chan, who was absent.
The Planning Department's own report, cited by both outlets, found data
centers in the city are concentrated in southeast San Francisco, a part of
the city that already carries a disproportionate share of its air
pollution burden — though the report stopped short of finding that
existing facilities are causing significant environmental harm on their
own. Supervisor Shamann Walton, who sponsored the original pause in
October, also sponsored this extension.

**Why it matters:** San Francisco's first 45-day pause is already on our
[moratorium tracker](/moratoriums.html), where it's flagged as
"fixed_undated" because early coverage couldn't agree on an effective
date. This extension is the city buying itself more time precisely because
its own study wasn't finished — not because of outside pressure. One
specific project, the NOVVA data center in Bayview, had been planning to
grow from 9 to 36 megawatts by 2028; that expansion stays frozen for
another ten months.

**Context: an unfinished environmental study can itself be the reason to
extend a pause.** Several of the moratoriums we track exist specifically
to buy time for a study the locality hasn't finished yet. When a report
comes back incomplete or inconclusive, as San Francisco's did, extending
the pause until the study is done is the course that design points to.
For a moratorium passed "to study impacts," much depends on what the study
is supposed to answer, and whether an incomplete answer extends the pause
or ends it. See the
[California state page](/states/california.html) and the
[community page for San Francisco](/communities/san-francisco-ca.html).

*Sources: [SFist, Nov 17](https://sfist.com/);
[San Francisco Standard, Nov 17](https://sfstandard.com/);
[Mission Local, Nov 17](https://missionlocal.org/)*

---

### 4. Lansing, New York votes to ban data centers 3-2 — but a landowner petition could void it

**What happened:** The Lansing Town Board voted 3-2 on Nov. 18 for a zoning
change that would prohibit data centers and cryptocurrency mining
facilities townwide, according to
[Fingerlakes1](https://www.fingerlakes1.com/) and the
[Cornell Daily Sun](https://www.cornellsun.com/). But a group of
landowners — organized around TeraWulf, the company behind a proposed
300-megawatt AI data center on Cayuga Lake — delivered a written protest
petition the day before the vote. Under New York Town Law Section 265, a
valid protest signed by owners of a large enough share of the affected
land raises the threshold for approval from a simple majority to
three-fourths of the board — four of Lansing's five members, not three.
[Fingerlakes1](https://www.fingerlakes1.com/) reported the town was still
verifying whether the petition's signers actually own enough of the
affected land to trigger that higher bar.

**Why it matters:** A 3-2 vote reads as a win in a headline. Whether it
legally *is* one depends on a procedural question — acreage ownership
percentages on a petition — that most residents watching a town board
meeting have never heard of and that may not be resolved for days or weeks
after the vote itself.

**Context: in New York, and in some other states, a landowner protest
petition can quietly change the number of votes a zoning change needs.**
After a close local vote on a data center ban or ordinance, whether the
result is final can depend on whether the state's zoning enabling law
lets a qualifying group of affected landowners (not voters generally,
specifically landowners) force a supermajority, and on the exact
threshold, which is an acreage percentage, not a signature count. See the
[New York state page](/states/new-york.html) and the
[moratorium tracker](/moratoriums.html) for how we flag a status that
hasn't actually settled yet.

*Sources: [Fingerlakes1, Nov 18 & Nov 20](https://www.fingerlakes1.com/);
[Cornell Daily Sun, Nov 19 & Nov 21](https://www.cornellsun.com/);
[WBNG, Nov 18](https://www.wbng.com/)*

---

### 5. Olyphant, Pennsylvania takes the money instead of the fight: a $101 million settlement, no ban

**What happened:** Olyphant Borough Council voted 5-2 on Nov. 17 to settle
its lawsuit with ERCOR Triboro LLC and approve a community benefits
agreement worth $101 million over 15 years, clearing the way for the
seven-building, roughly 470-acre Project Triboro data center campus,
according to [WVIA](https://www.wvia.org/). Under the deal, the developer
is allowed to skip the borough's conditional-use review process — the
public hearing track the project would otherwise have had to clear — in
exchange for guaranteed payments: $5 million a year for 15 years, plus
additional milestone payments tied to each building permit issued. Several
residents spoke against the deal before the vote, and WVIA reported the
agreement does not include the Mid Valley School District, which will host
the project's tax and infrastructure impact without being a party to the
settlement that was supposed to address it.

**Why it matters:** Olyphant had been fighting ERCOR Triboro in court; this
settlement ends that fight by giving the borough guaranteed cash instead of
the conditional-use hearings where residents could have pushed for
specific limits (noise, setbacks, water use) project by project.

**Context: a CBA that trades away a public hearing trades away more than
a vote.** A community benefits agreement is only as good as
what it actually locks in, and what it gives up to get there. Olyphant's
deal secures a payment schedule, but it also waives the conditional-use
process — the mechanism that would have let the borough attach
project-specific conditions as each building came up for approval. And a
CBA negotiated by one government body doesn't automatically cover every
body with a stake in the outcome: a school district that isn't a signatory
has no claim on the settlement, even though it's the one that will see new
students, new infrastructure demands, or new tax base depending on how the
deal is actually structured. See the
[community page for Olyphant](/communities/olyphant-pa.html).

*Sources: [WVIA, Nov 18](https://www.wvia.org/);
[Scranton Times-Tribune, Nov 18](https://www.thetimes-tribune.com/)*

---

### 6. Effingham County, Georgia approves OpenAI's site plan — and punts its moratorium decision to January

**What happened:** Effingham County commissioners voted Nov. 17 to approve
the preliminary site plan for OpenAI's $20 billion Project Camellia data
center campus — now six buildings on more than 1,300 acres, up from an
earlier four-building design — while delaying a separate vote on a
proposed moratorium on future data center applications until January,
according to the [Atlanta Journal-Constitution](https://www.ajc.com/) and
[WTOC](https://www.wtoc.com/). [WRDW](https://www.wrdw.com/) reported some
residents in the crowd shouted "nay" and "shame" as commissioners voted.
The AJC reported the site plan approval is the second of three reviews the
project must clear before breaking ground, with a more detailed
development plan review still to come and construction targeted for early
2027.

**Why it matters:** We covered the lawsuits piling up against this project
in [an earlier piece](/blog/georgia-data-center-lawsuits-statesboro-effingham-2026) —
by November, Effingham County residents had filed a third suit alleging
racketeering. None of that litigation stopped this week's vote. A pending
lawsuit is not, by itself, a legal bar to a county continuing to approve
permits; only a court order — an injunction — can do that, and none has
been issued here.

**Context: "approved" rarely means the last approval, and a lawsuit
doesn't pause anything unless a judge says so.** Large projects
clear review in stages — rezoning, then a preliminary site plan, then a
detailed development plan, then permits — and a story that says a project
was "approved" is usually describing one stage, not the whole thing.
Separately, a lawsuit slows a project only if someone has asked for, and
been granted, a preliminary injunction; otherwise the county keeps
approving things on its normal schedule while
the case proceeds in parallel. See the
[Georgia state page](/states/georgia.html) and the
[Project Camellia dossier](/projects/openai-project-camellia-effingham-ga.html).

*Sources: [Atlanta Journal-Constitution, Nov 17](https://www.ajc.com/);
[WTOC, Nov 17](https://www.wtoc.com/);
[WRDW, Nov 18](https://www.wrdw.com/)*

---

### 7. Hillsboro, Oregon extends its data center moratorium for a third time

**What happened:** The Hillsboro City Council voted on Nov. 17 to extend
its data center land-use moratorium another six months, after nearly a
dozen residents spoke at the meeting, according to
[KPTV](https://www.kptv.com/). The council first adopted a 120-day
moratorium in July; Oregon state law caps a single moratorium at 120 days,
which is why Hillsboro's pause has had to come back for a council vote
more than once rather than run on a single long clock the way Virginia's
12-month pause or Rochester's one-year ban can.

**Why it matters:** Hillsboro is one of Oregon's established data center
hubs, alongside Prineville and The Dalles — see our
[hidden water cost of a single prompt](/blog/hidden-water-cost) for what
that kind of concentration actually costs a high-desert or suburban water
system. City leaders said they still want more research time before
writing permanent rules, which is the same justification Loudoun, San
Francisco and several towns on our tracker have used for their own
extensions this year.

**Context: a state's statutory cap on moratorium length sets how often a
town has to come back and vote.** Virginia caps a legislative pause at 12
months. Oregon caps one at 120 days. Those are wildly different rhythms
for the same tool, each set in the state's enabling statute. A town that
has to renew every four months holds more public votes on the question
each year than one that renews once a year. See the
[Oregon state page](/states/oregon.html) and the
[community page for Hillsboro](/communities/hillsboro-or.html).

*Sources: [KPTV, Nov 18](https://www.kptv.com/)*

---

### What to watch next week

- **Minneapolis** — what the Planning Commission's Dec. 14 draft looks
  like, and whether it can find nine votes this time
- **Lansing, NY** — whether the TeraWulf-backed landowner petition is
  validated, and whether the board's 3-2 vote ends up needing a fourth
  vote it doesn't have
- **Olyphant, PA** — whether the Mid Valley School District pursues its
  own remedy now that the borough has settled without it
- **Effingham County, GA** — what the county decides on its delayed
  moratorium vote in January, and whether any of the three pending
  lawsuits reach a ruling before then
- **Loudoun County, VA** — how the county works through its backlog of 33
  pending applications that the new pause doesn't cover
- **San Francisco** — whether the Planning Department's extended study
  finds the "significant" environmental impact that would let supervisors
  extend the pause even further, up to 22 months total

---

*Every Sunday we cover the week's most important data center stories,
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "anthropic-ipo-900-billion-compute-community-pledges-2026",
        "art": "negotiation",
        "section": "stories",
        "title": "Anthropic Went Public With $900 Billion in Compute Commitments. Here Are the Promises It Made to the Towns That Host It.",
        "seo_title": "Anthropic IPO: $900B compute, community pledges",
        "date": _dt.date(2026, 11, 20),
        "author": "GridWatch AI",
        "tags": ["Anthropic", "IPO", "Texas", "Navarro County", "Corsicana",
                 "Riot Platforms", "community benefit agreement", "demand response",
                 "natural gas", "tax incentives"],
        "summary": "Anthropic began trading on Nov. 19. Its prospectus discloses about $900.9 billion in commitments, nearly all for compute and data centers, and repeats a pledge to cover electricity price increases its data centers cause. The company has also published commitments on tax incentives, NDAs and community benefit agreements. The prospectus names no sites. One landlord's filing does, in Navarro County, Texas, and its terms are worth reading against the pledges.",
        "body": """Anthropic, the company behind the Claude AI models, began trading on the
Nasdaq on Nov. 19 after raising $81.3 billion, which
[Bisnow described](https://www.bisnow.com/news/national/data-center-capital-markets/anthropic-record-ipo-reverberates-across-data-center-sector)
as the largest stock market debut on record.

The part of the offering that matters to a host community is in the
[final prospectus filed with the SEC](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm).
It discloses committed spending of about $900.9 billion, which the company
says is substantially all for compute and infrastructure. About $451.6
billion of that is expected to be spent before the end of 2030. The total
does not include a further $150 billion to $175 billion in arrangements with
no fixed dollar amount.

That money becomes buildings, substations and power plants in specific
counties. The prospectus does not say which ones. It contains no megawatt
figures and no U.S. site names. Where Anthropic is going shows up instead in
its landlords' filings. This post reads them for one site
and sets it beside what the company has promised.

## What Anthropic has promised

Anthropic has made more specific public commitments to host communities than
most companies in this business. They are in three places.

**In the prospectus.** The company states that it has publicly committed to
covering the cost of electricity price increases to consumers caused by its
data centers, including both the electricity and the infrastructure to
deliver it. It tells investors these commitments have raised its operating
costs and will continue to. A promise repeated in an SEC filing carries more
weight than one in a blog post, because misstating it to investors has
consequences.

**In its February announcement.** In
[a post titled "Covering electricity price increases"](https://www.anthropic.com/news/covering-electricity-price-increases),
Anthropic said it would pay for the grid upgrades needed to connect its data
centers, work to bring new generation online, and cover demand-driven price
effects where that generation is not yet built. For capacity it leases
rather than owns, the same post says it is exploring further ways to do
this. That is softer language.

**On its policy page.** A page titled
["Our approach to responsible data center development"](https://www.anthropic.com/policy/infrastructure)
says the company will not accept local tax incentives for future sites, will
commit tens of millions of dollars to a community benefit agreement for each
data center, will not ask public officials to sign nondisclosure agreements,
and will publish a market-by-market method for calculating its effect on
power prices. It says the commitments apply to every site Anthropic owns or
leases. The page carries no date, and we could not find the published
method.

On the day of the listing, co-founder Daniela Amodei told CNBC that the
company needs to listen to what host communities want and repeated the
electricity pledge, according to
[CNBC's transcript](https://www.cnbc.com/2026/11/19/cnbc-exclusive-transcript-anthropic-co-founders-dario-and-daniela-amodei-speak-with-andrew-ross-sorkin-on-cnbc-today.html).

## One site on paper: Corsicana, Texas

Riot Platforms, a bitcoin mining company, names Anthropic as a tenant in its
[quarterly report filed Nov. 4](https://www.sec.gov/Archives/edgar/data/1167419/000110465926122417/riot-20260930x10q.htm).
According to that filing:

- Anthropic leased land and power infrastructure at Riot's campus in
  Corsicana, in Navarro County, for **910 megawatts** of computing load,
  delivered in three phases from June 2027 to July 2028.
- The initial term runs until 15 years after the last phase is delivered,
  with two five-year extensions.
- The lease is triple-net: the tenant bears taxes, insurance, site expenses
  and the cost of electricity.
- A second lease covers **191 megawatts** at Riot's site in Rockdale.

One clause bears directly on the Texas grid. The
filing says Riot may not curtail the tenant's power load, other than as
mandatorily ordered by the utility or grid operator, or enroll the premises
in voluntary demand response programs without the tenant's consent.

Riot's bitcoin mining, by the same filing, takes part in demand response,
which means it can be paid to switch off when the grid is short. Mining is
easy to interrupt. AI computing is not. Under this lease, load that used to
be available to the grid in a pinch becomes load that stays on unless the
grid operator orders otherwise or Anthropic agrees.

That is not a broken promise. Anthropic's February post says it will invest
in ways to reduce its draw at peak times, and nothing in the lease stops it
from consenting. But the lease puts that decision with the tenant, in a
state that has been through grid emergencies.

## What the documents do not show

None of what follows is an accusation. These are the things we looked for
and did not find.

1. **A signed community benefit agreement at Corsicana or Rockdale.** The
   policy page promises tens of millions per data center,
   and says the company committed millions to repair a water system near
   one Texas data center, without naming the town. We found no signed
   agreement at any named site.
2. **Whether the tax-incentive pledge covers a leased site with a history.**
   Navarro County commissioners
   [declined a reinvestment zone Riot requested in 2024](https://www.corsicanadailysun.com/news/commissioners-deny-reinvestment-zone-disapprove-bitcoin-tax-abatements/article_c294df5a-e075-11ee-a6d7-33f12c762991.html)
   after residents objected. We have not confirmed what, if any, abatement
   applies to the site today. Because the lease makes Anthropic bear the
   property taxes, the question of whether "no local tax incentives at future
   sites" covers an existing landlord arrangement is one for the company and
   the county.
3. **The price method.** The pledge to cover price increases
   depends on how the increase is measured. Until the method is published,
   nobody outside the company can check the arithmetic.
4. **How much of the power is gas.** The prospectus says some planned
   facilities rely on dedicated on-site natural gas generation, with fuel
   costs passed through to Anthropic without a cap. The policy page says
   much of its new power is natural gas. On-site gas plants need air
   permits, and those have public comment periods.

## It is not only Texas

The prospectus warns investors that opposition to data centers has become
more organized and that the company's public profile may draw particular
attention to projects associated with it. A week of news from Australia
shows what that looks like. Reuters reported on Nov. 20 that a developer's
filing for a 1.44-gigawatt campus about 250 kilometers west of Brisbane,
with Anthropic as anchor tenant, drew nearly 600 public submissions, of
which 595 opposed it or asked for delay
([via ThePrint](https://theprint.in/world/anthropics-australian-data-centre-overwhelmingly-opposed-by-residents/3103784/)).

## See also

- [Milam County, Texas community briefing](/communities/milam-county-tx.html),
  for the Rockdale site.
- [Texas state page](/states/texas.html): projects, local moratoriums and
  the utility commission.
- [Company scorecards](/companies/index.html): what operators have conceded
  elsewhere.
- [Nvidia Is Guaranteeing $105 Billion for One Data Center Campus in Pike County, Ohio](/blog/nvidia-118-billion-guarantees-pike-county-ohio-2026)
""",
    },
    {
        "id": "house-results-data-center-records-2026",
        "art": "checklist",
        "section": "stories",
        "title": "434 House Races Have a Winner. Only 78 of Them Ever Said Anything Specific About Data Centers.",
        "seo_title": "2026 House results: who has a data center record",
        "date": _dt.date(2026, 11, 19),
        "author": "GridWatch AI",
        "tags": ["election 2026", "House", "New Jersey", "Maine", "Wyoming",
                 "New York", "Virginia", "super PAC", "ratepayers", "accountability"],
        "summary": ("Our House tracker now records a result for every one of the 440 seats "
                   "on the ballot: 434 winners and six races still in a recount or runoff."
                   " Seventy-eight winners have a documented position on data centers. "
                   "Another 240 are on the record only for one near-unanimous vote. The "
                   "rest have said nothing we could find, including the new member for the"
                   " South Jersey district where Vineland sits. What the results show, and"
                   " where they cut against the easy story."),
        "body": """Every seat on the 2026 House ballot now has a result on our
[House race tracker](/house-winners.html): 434 with a winner and six still
open. Each result links to the page it was read from. Most are news
organizations' calls. Fifty are marked certified because the state itself
labels its results official.

The New York Times counted
[257 Democratic seats with seven races uncalled as of Nov. 17](https://gvwire.com/?p=278474).
That is the national picture. This post is about a narrower question: what
has each representative actually said about data centers?

For most districts, the answer is very little.

## The count

Of the 434 winners in our records:

- **78 have a documented position** on data centers. Of those, 59 lean
  toward what we call guardrails (data centers pay their own costs, or the
  community gets a say), 14 are mixed, and 5 lean toward building faster
  without a matching safeguard on the record.
- **240 are on the record only for one vote.** In September the House passed
  the Ratepayer Protection Act 417-3. A yes on a bill nearly everyone voted
  for tells you little about any one member, so we show it and do not score
  it.
- **116 have no record we could find.** Many of these are new members.

So roughly one winner in five has said something specific on the issue.

## Leaning toward faster buildout did not cost House members their seats

In the [Senate](/blog/senate-results-data-center-promises-2026), the two
candidates whose records leaned toward faster buildout both lost. It would
be tidy to report a pattern. The House data does not support one.

Of the 8 House candidates with that lean whose races are decided, 5 won.
All five are incumbents. Three lost, including Mike Lawler in
New York's 17th District, who had
[opposed his governor's data center moratorium](https://www.foxbusiness.com/media/new-york-republican-congressman-rips-hochul-policies-sending-businesses-dont-come-here-message),
and Rob Wittman in Virginia's 1st.

The results cut the other way too. In Maine's 2nd District, Paul LePage, who
[described himself as a big fan of data centers](https://www.bangordailynews.com/2026/08/24/politics/elections/paul-lepage-big-fan-data-centers-joam40zk0w/)
(his campaign said afterward that he supports "sensible regulation," so we
record him as mixed), won the open seat over a Democrat who favored ratepayer and community
benefit benchmarks. And two Republicans with guardrails records lost their
seats anyway: Gabe Evans in Colorado's 8th, the
[lead Republican sponsor of the Ratepayer Protection Act](https://broadbandbreakfast.com/house-committee-approves-package-to-address-data-centers-growing-energy-demands/),
and Jeff Van Drew in New Jersey's 2nd.

In House races, incumbency and the national mood decided more than any
candidate's data center position did. Reading the House results as a
referendum on data centers goes beyond the evidence.

## New Jersey's 2nd: a new member with no record

This one is close to home for us. New Jersey's 2nd District covers the
southern end of the state, including Vineland, where the state
[fined a data center $1.07 million](/blog/vineland-dataone-fine-order-2026)
in September.

Van Drew, the Republican incumbent, had introduced, with Rep. Riley, the
[FAIR Data Act](https://riley.house.gov/2026/07/13/riley-introduces-bill-to-stop-data-center-projects-from-driving-up-energy-bills/),
a bipartisan bill to stop data center projects from passing grid upgrade
costs to residential customers. He lost to Democrat Zack Mullock.

We have found no documented statement or action by Mullock on data centers.
That is not a criticism of him. It is a gap, and it may be a gap in our
research. But it means the district with one of the most contested data
centers in the state is now represented by someone whose position residents
cannot look up. If you have a source, [send it to us](/about.html).

## New members who did take a position

Several first-time winners arrive with something on the record:

- **Wyoming at-large: Chuck Gray**, a Republican, said at an August forum
  that he opposes AI data centers, and Cowboy State Daily
  [reported](https://cowboystatedaily.com/2026/08/05/u-s-house-forum-gray-hammers-data-centers-clashes-with-host/)
  he alone among the candidates indicated a desire to ban them federally.
  The same article notes he voted in 2021 to keep Wyoming's data center tax
  exemption.
- **Utah's 1st: Ben McAdams**, a Democrat, opposed the Stratos project in
  Box Elder County.
- **New Hampshire's 1st: Stefany Shaheen** supported a moratorium, saying
  municipalities were not yet prepared, per
  [Spectrum News](https://spectrumnews1.com/ma/worcester/news/2026/09/08/new-hampshire-data-centers-shaheen-pappas-ayotte).
- **Colorado's 1st: Melat Kiros** supports a nationwide moratorium on data
  center construction,
  [Drop Site News reported](https://www.dropsitenews.com/p/aipac-ai-degette-melat-kiros-colorado).
- **Connecticut's 1st: Luke Bronin** has called for developers to pay their
  fair share, [according to the American Prospect](https://prospect.org/2026/05/21/meet-connecticuts-billionaire-backed-dark-money-democrat-bronin-larson-congress/).
  The article does not quote him.

Opposition to data centers is not confined to one party. Gray and Kiros
agree on little else.

## How the AI industry's money did

Two networks of AI-focused super PACs spent in House general elections.
[Fortune tallied the results](https://fortune.com/2026/11/04/candidates-backed-by-ai-super-pacs-result/)
the day after the election, and we checked each race against our own
records.

Candidates the networks backed who **lost**: Aaron Flint in Montana's 1st
($590,428), Laurie Buckhout in North Carolina's 1st ($509,067), Scott
Singer in Florida's 25th ($857,426), Carlos De La Cruz in Texas's 35th
($1,492,321), Rhett Marques in Alabama's 2nd ($974,908) and Alex Mealer in
Texas's 9th ($647,075).

Candidates they backed who **won**: Jared Moskowitz in Florida's 25th,
Brian Poindexter in Ohio's 7th and Bob Brooks in Pennsylvania's 7th, all
Democrats. Jace Yarbrough in Texas's 32nd was uncalled when Fortune
published and has since been called the winner.

The dollar figures are Fortune's. One of the networks, Leading the Future,
[told TechCrunch](https://techcrunch.com/2026/11/04/ai-pacs-spent-millions-trying-to-shape-congress-heres-how-they-fared/)
before the election that it sees primaries as a better use of its money, and
it plans to keep spending in 2028. That matters for the next cycle. A primary is where a candidate with no
record acquires one, and where far fewer voters are watching.

## Still open

Six races have no winner in our records:

- **Minnesota's 1st, North Carolina's 5th and 10th:** recounts. In the first
  two the margin is a few hundred votes.
- **California's 23rd:** not yet called.
- **Louisiana's 5th and 6th:** runoffs on Dec. 12.

We will update each when it is settled. California counties certify by
Dec. 3 and the state by Dec. 11,
[according to AP](https://www.ajc.com/news/2026/11/more-than-a-dozen-key-races-remain-too-early-to-call-one-week-after-election-day/).

## Why the House matters here

The federal government does not decide whether a data center gets built in
a given county. The county does. But Congress sets the rules for who pays for
the transmission lines, and that is the part that shows up on residential
bills. The [House tracker](/house-winners.html) lists each member's cited
record and the date we read it.

## See also

- [2026 House race tracker](/house-winners.html): all 440 seats, results and
  cited positions.
- [Nine Senate Seats Flipped. Here Is What the Winners Put in Writing About Data Centers.](/blog/senate-results-data-center-promises-2026)
- [Officials scorecard](/scorecard.html): votes and signed laws, graded.
- [Your electric bill](/bills.html): how transmission costs are divided.
""",
    },
    {
        "id": "nvidia-118-billion-guarantees-pike-county-ohio-2026",
        "art": "money",
        "section": "stories",
        "title": "Nvidia Is Guaranteeing $105 Billion for One Data Center Campus in Pike County, Ohio",
        "seo_title": "Nvidia's $105B guarantee for Pike County, Ohio campus",
        "date": _dt.date(2026, 11, 18),
        "author": "GridWatch AI",
        "tags": ["Nvidia", "Ohio", "Pike County", "PORTS", "OpenAI", "SoftBank",
                 "financing", "natural gas", "transmission", "AEP Ohio"],
        "summary": "Nvidia's quarterly filing on Nov. 17 shows the chipmaker standing behind $118 billion in guarantees for other companies' data centers. $105 billion of it backs a single site: the PORTS-Pike campus on the old uranium enrichment plant in Pike County, Ohio. What the filing says, what was promised to the county in August, and the state approvals that are still ahead.",
        "body": """Nvidia reported quarterly results on Nov. 17. The headline numbers were
[revenue of $115.8 billion, up 103% from a year earlier, with $107.6 billion of it from data centers](https://investor.nvidia.com/news/press-release-details/2026/NVIDIA-Announces-Financial-Results-for-Third-Quarter-Fiscal-2027/default.aspx).

The number that matters locally is in a different document. The
[CFO commentary filed with the SEC the same day](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000088/q3fy27cfocommentary.htm)
shows Nvidia has issued guarantees with a maximum exposure of $118.0 billion
to help other companies build data centers. Of that, $105.0 billion is
credit support for one project: SB Energy's PORTS-Pike Technology Campus in
Pike County, Ohio.

A company that sells chips is now backing the land, the power and the
buildings. That shows how badly the industry wants this site finished. It
does not mean the site has its approvals.

## What the filing says

According to the CFO commentary, as of Oct. 25:

- **$105.0 billion** in credit support for SB Energy covers the land, power
  and building shells for about **4.25 gigawatts across nine buildings** at
  PORTS-Pike. The campus is to host Nvidia hardware under 20-year leases to
  OpenAI.
- The guarantees take effect **building by building**, as each one is
  complete and ready for service. Nvidia expects the first in its fiscal
  2029. No payments have been made.
- There is an option covering roughly **3.8 more gigawatts**.
- A further **$9.5 billion** is credit support for power and systems, and
  **$3.5 billion** guarantees land, power and shells for smaller cloud
  companies.

On the earnings call, interim chief executive Colette Kress described the
guarantees as conditional. As
[TechCrunch reported](https://techcrunch.com/2026/11/18/nvidia-clarifies-when-it-will-and-wont-keep-financing-neoclouds/),
she said a guarantee applies only after the customer has secured its own
financing and the facility is built with Nvidia products installed.
[Data Center Knowledge](https://www.datacenterknowledge.com/data-center-chips/nvidia-ai-surge-comes-with-118-billion-in-guarantees)
confirmed the same breakdown of the $118 billion.

So this is not Nvidia writing a $105 billion check to Pike County. Under the
terms Nvidia disclosed in August, it is Nvidia promising SB Energy, the
landlord, that if a building is finished and OpenAI stops paying, Nvidia
will cover the shortfall between a guaranteed minimum lease value and
whatever a replacement lease or sale brings in. OpenAI has agreed to
reimburse Nvidia. That makes the project easier to finance. It does nothing
about permits.

## Why chips now come with land and power

The same filing lists what Nvidia has committed to buy from its own
suppliers: $390 billion, up from $279 billion a quarter earlier. Chips
ordered on that scale need somewhere to run.

A trade press account of the call,
[from SiliconANGLE](https://siliconangle.com/2026/11/19/what-we-learned-from-nvidias-first-earnings-call-without-jensen-huang/),
says Kress listed land, power and shell readiness first among the criteria
for deciding which customers get chips. The filing also shows $74 billion of
data center leases, with Nvidia itself as the tenant, that have not yet
started and run up to 20 years.

In plain terms, the constraint on this industry is no longer chips. It is
sites with power. That is why a site like the one in Pike County is worth a
$105 billion guarantee, and why developers push so hard at the county and
state level.

## What Pike County was told in August

The project was announced Aug. 17 in a
[joint release attached to an SEC filing](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000069/sbeoainvidia-portsrelease.htm).
It describes a campus on and around the decommissioned Portsmouth Gaseous
Diffusion Plant with:

- **8 gigawatts** of computing load in total, of which the first 4.25 are
  the part Nvidia is backing.
- **At least 10 gigawatts of new power generation**, to be built by SB
  Energy and SoftBank.
- **At least $4.2 billion** in regional grid investment, which the release
  describes as designed to protect ratepayers. AEP Ohio is the utility.
- An **$80 million community fund**, half from SB Energy and half from
  OpenAI.

[OpenAI's own announcement](https://openai.com/index/openai-joins-ports-pike-project/)
adds that the first 800 megawatts are expected in 2028, largely on existing
AEP infrastructure, with construction running through 2032. It says later
phases need new power plants, including natural gas, and new transmission
lines. It describes cooling as closed-loop and air-cooled, and puts the job
count at 35,000 in construction and 2,500 long-term. It says SB Energy will
pay the full cost of grid upgrades.

Those are the developers' figures and the developers' promises. For scale,
8 gigawatts of computing load is roughly the output of seven large nuclear
reactors, and an $80 million community fund is less than one-tenth of one
percent of the $105 billion Nvidia is guaranteeing.

## What still needs approval

Trade publication
[Data Center Frontier reported in August](https://www.datacenterfrontier.com/hyperscale/article/55398883/ports-pike-takes-shape-as-an-8-gw-ai-infrastructure-model)
that:

- About 9.2 gigawatts of the planned generation is natural gas.
- AEP Ohio's related project is roughly 50 miles of 765-kilovolt
  transmission line from Pike County to Gallia County, which needs approval
  from the Ohio Power Siting Board. AEP says the data center customer pays.
- The project is on a federal fast-track permitting list with the Army Corps
  of Engineers as lead agency, and Ohio EPA had found a water-quality filing
  incomplete in July.

We have not re-checked the status of those approvals since August, so they
describe what was pending then, not current status. The Ohio Power
Siting Board holds public hearings and accepts public comments on
transmission lines. A line across two counties affects landowners well
outside Pike County.

## What the disclosures leave open

Under Nvidia's August disclosure, if a building is finished and OpenAI stops
paying, Nvidia covers the shortfall up to the $105 billion cap. That protects
the landlord; the disclosures do not address the county's tax base or the
utility's other customers. The $4.2 billion grid investment is described in a
press release, and a press release is not a tariff; neither announcement says
whether the commitment is written into a rate schedule approved by the Public
Utilities Commission of Ohio. The terms of the $80 million fund, including who
controls it, over how many years, and what happens to it if only the first
phase is built, have not been published. And more than 9 gigawatts of gas
generation means air permits, each with a public comment period.

Ohio's governor-elect has said she backs a conditional moratorium, as we
covered in
[our post on the governors' pledges](/blog/governors-elect-data-center-moratorium-pledges-2026).
Nothing reported so far says how that would apply to a project already
announced and on a federal permitting track.

## See also

- [PORTS Technology Campus project dossier](/projects/softbank-ports-piketon-oh.html):
  the timeline and the public records trail.
- [Ohio state page](/states/ohio.html): other projects, moratoriums and the
  state utility commission.
- [Your electric bill](/bills.html): how grid upgrade costs reach customers
  who never asked for them.
""",
    },
    {
        "id": "governors-elect-data-center-moratorium-pledges-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Five Governors-Elect Promised a Data Center Pause. Here Is What a Governor Can Actually Do.",
        "seo_title": "Governors-elect and data center moratorium pledges",
        "date": _dt.date(2026, 11, 17),
        "author": "GridWatch AI",
        "tags": ["election 2026", "governors", "Texas", "Georgia", "Ohio",
                 "Kansas", "Wisconsin", "Michigan", "Arizona", "moratorium",
                 "utility commission"],
        "summary": "Of 34 winning candidates for governor, 32 backed tighter rules on data centers and 12 backed a ban or moratorium, according to a tally cited by the Associated Press. The pledges are real. So are the limits: a governor cannot repeal a tax break alone, cannot freeze a permit already issued, and an executive-order pause may not survive a lawsuit. A state-by-state read of what was promised and which lever it depends on.",
        "body": """Of the 34 candidates who won a governor's race this month, 32 supported
stronger regulation of data centers and 12 supported a ban or moratorium.
That count comes from the research group Data Center Watch and was
[reported by the Associated Press](https://www.nbcwashington.com/news/national-international/ai-data-centers-midterm-elections/4179349/)
on Nov. 6.

A governor-elect's moratorium pledge can sound like the end of a local
fight. It is not. A governor has three real levers:
executive orders over state agencies, appointments to the commissions that
regulate utilities and permits, and a signature on whatever the legislature
passes. Almost every pledge below depends on one of those, and each has a
limit.

## Texas: a pause tied to the Legislature

Gina Hinojosa defeated Gov. Greg Abbott and takes office Jan. 19. During the
campaign she pledged a moratorium on data center approvals that would last
until the Legislature meets and passes protections,
[the Texas Tribune reported](https://texastribune.org/2026/11/04/data-center-texas-pause-gina-hinojosa-governor-policies/).
Her stated priorities are union hiring, water protection, no nondisclosure
agreements, no shifting of electricity costs onto other customers, and an end
to the sales-tax subsidy.

Two limits apply. First, the tax break. A 2025 state Comptroller report put
the data center sales-tax exemption at more than $1 billion that year, rising
to about $1.75 billion a year by 2030, and a Rice University economist told
[CBS Austin](https://cbsaustin.com/news/local/could-democrats-election-wins-reshape-texas-data-center-tax-policy)
that the governor cannot repeal it on her own. That takes the Legislature,
where Democrats won the House 78-63 but Republicans kept the Senate 19-12,
according to a
[post-election client alert from the law firm Brownstein](https://bhfs.com/insight/post-election-state-of-play-states-tax-and-spend-plans-for-2027-2028).
The same alert notes that repeal has support on both sides, since Abbott had
proposed it too.

Second, existing projects. A University of Houston lecturer told
[ABC13 Houston](https://abc13.com/post/governor-elect-gina-hinojosa-vows-ban-future-data-centers-texas/20021143/)
that a pause applies to future projects and that already-permitted ones
cannot be frozen. What a Texas governor can do over time is reshape the
Public Utility Commission and the state environmental agency through
appointments.

In Texas, that means a project with permits in hand remains a county-level
matter, and the next decision point is the legislative session that opens in
January.

## Georgia: an executive order of uncertain footing

Keisha Lance Bottoms, who won the Georgia governor's race, said she would
sign an executive order imposing a temporary moratorium on new data center
approvals. Local station WRDW reported the pause
[could last a month to six months or longer](https://www.wrdw.com/2026/11/06/election-may-bring-reckoning-data-centers-georgia/)
and would mainly affect future rezonings and tax deals, not approved
projects.

The
[Atlanta Journal-Constitution reported](https://www.ajc.com/business/2026/11/data-center-elections/)
that it is unclear whether such an order would survive a legal challenge,
and that the industry will not support a statewide moratorium. In Georgia, zoning belongs to counties and cities. An order
aimed at state agencies does not rewrite a county's zoning code, which is
why the local moratoriums already on our
[tracker](/moratoriums.html) still matter.

Georgia voters also flipped the Public Service Commission to a 3-2
Democratic majority. One Democratic commissioner, Peter Hubbard, who was
re-elected, said stopping data centers is not in his power or his interest,
[Atlanta News First reported](https://www.atlantanewsfirst.com/2026/11/06/georgias-newly-flipped-utility-commission-targets-power-bills-shutoffs-data-centers/).
What a commission controls is who pays for the power plants and lines, which
is the part that reaches customers' bills.

## Ohio, Kansas, Wisconsin

- **Ohio.** Amy Acton backs a conditional moratorium: projects would have
  to cover all their utility costs, use union labor and locate on old
  industrial sites. She also promised to claw back incentives, according to
  [Scripps News](https://www.news5cleveland.com/politics/america-votes/voters-elected-governors-to-curb-data-centers-lowering-bills-for-gas-and-groceries-is-harder).
- **Kansas.** AP called the race for Cindy Holscher, NPR reported on
  Nov. 12. She
  [called for a moratorium on new data centers](https://www.kuow.org/npr-news/2026-11-12/cindy-holscher-wins-in-kansas-holding-governors-office-for-democrats)
  during the campaign.
- **Wisconsin.** David Crowley moved to backing a moratorium during the
  campaign, per the AP report above. We found no local reporting on how he
  intends to carry it out.

None of these three has published a mechanism or a date. Until one does,
each is a stated intention.

## The quieter lever: who sits on the utility commission

Five incoming governors campaigned on appointing utility commissioners who
would put ratepayers first: Acton in Ohio, Jocelyn Benson in Michigan,
Crowley in Wisconsin, Aaron Ford in Nevada and Hannah Pingree in Maine,
according to
[Heatmap News](https://heatmap.news/daily/the-anti-utility-election).
Ford also pledged to pause and review data center tax abatements, per a
[Columbia University energy policy analysis](https://www.energypolicy.columbia.edu/how-the-midterm-results-could-affect-data-center-growth-and-electricity-prices-qa/).

This is slower than a moratorium and likely to last longer. A commission
decides whether a utility's new substation for a data center is paid for by
the data center or spread across every customer. Appointments take effect as
terms expire, so the change arrives over years.

Two results are easy to misread:

- **Arizona.** Democrats Jonathon Hill and Clara Pratte won seats on the
  Corporation Commission, where Republicans had held all five,
  [KJZZ reported](https://www.kjzz.org/elections/2026-11-06/democrats-jonathon-hill-and-clara-pratte-win-seats-on-arizona-corporation-commission-elex).
  By our arithmetic that leaves a 3-2 Republican majority. The commission
  did not change hands.
- **Michigan.** Voters passed a measure barring regulated utilities from
  making campaign contributions with 81% of the vote, and the state's two
  largest utilities have sued to block it,
  [Latitude Media reported](https://www.latitudemedia.com/news/michigan-is-a-test-bed-for-democrats-energy-affordability-promises/).
  Advocates expect Benson to pursue a pause, but her transition team did not
  comment, and the same report notes a pause may need the Legislature
  because siting there is largely local.

## How much of the buildout this touches

The Columbia analysis estimates that the five states where the governorship
changed party (Texas, Georgia, Ohio, Iowa and Nevada) hold about 142.5
gigawatts of announced data center demand, roughly 41% of the national
pipeline. Its authors estimate slowdowns could affect up to about 50
gigawatts over two to three years, or under 10 gigawatts if the pauses are
short.

Those are estimates of announced projects, many of which would never have
been built. They show where the pressure is, not what will happen.

## What the pledges do not change

No pledge above stops a project that already has its permits, and none takes
effect before January. Each depends on a different lever, an executive order,
a bill or an appointment, with its own timing. Rate cases and large-load
tariffs are where the cost question is decided; each state's commission and
its open dockets are on our [PUC directory](/puc.html). A local pause with an
end date still expires on that date, whoever is governor; end dates are on
the [moratorium tracker](/moratoriums.html).

## See also

- [Nine Senate Seats Flipped. Here Is What the Winners Put in Writing About Data Centers.](/blog/senate-results-data-center-promises-2026)
- [Moratorium tracker](/moratoriums.html): every local and state pause we
  have sourced, with end dates.
- [Your state page](/states/index.html): the projects, megawatts and rate
  pressure behind these pledges.
- [Officials scorecard](/scorecard.html): what sitting governors have
  signed.
""",
    },
    {
        "id": "senate-results-data-center-promises-2026",
        "art": "oversight",
        "section": "stories",
        "title": "Nine Senate Seats Flipped. Here Is What the Winners Put in Writing About Data Centers.",
        "seo_title": "2026 Senate results: winners' data center promises",
        "date": _dt.date(2026, 11, 16),
        "author": "GridWatch AI",
        "tags": ["election 2026", "Senate", "Texas", "Ohio", "North Carolina",
                 "South Carolina", "Maine", "Michigan", "ratepayers", "accountability"],
        "summary": "All 35 Senate races on the 2026 ballot now have a called winner. Thirteen of those winners left a documented position on data centers during the campaign, and twelve of the thirteen promised some version of the same thing: data centers pay their own way. This post lists who promised what, with the source for each, and what none of it guarantees.",
        "body": """All 35 U.S. Senate races on the Nov. 3 ballot now have a called winner, and our
[Senate winners page](/senate-winners.html) records each one with the page the
result was read from. The Associated Press count stands at
[56 Democratic seats to 44 Republican, with nine seats changing party](https://www.adn.com/politics/2026/11/17/democrat-mary-peltola-wins-us-senate-race-in-alaska-beating-incumbent-republican-dan-sullivan/),
which AP describes as the most flips since 1958.

Beyond the party count, this post looks at what each winner said about data
centers while asking for the job. That is what the tracker was built to
hold, and this is the first time it can be read as a record of campaign
commitments rather than a voter guide.

One caution before the list. Every result here is a news organization's call
or projection. None had been certified by a state when we read them. Alaska's
certification is targeted for Nov. 25, and Mississippi, where the winner led
by about 2,600 votes, certifies Dec. 3, according to
[AP's rundown of outstanding races](https://www.ajc.com/news/2026/11/more-than-a-dozen-key-races-remain-too-early-to-call-one-week-after-election-day/).
The Justice Department had sued to block certification in Alaska; on
Nov. 19 it
[told the appeals court it is no longer pursuing the case](https://www.kyuk.org/politics/2026-11-19/doj-abandons-lawsuit-that-sought-to-pause-certification-of-alaskas-us-senate-election),
and the state's elections director has said she intends to certify the
result.

## The count

Of the 35 winners, 13 have a documented position on data centers in our
records. Twelve of those 13 lean toward what we label guardrails: a documented
position that data centers should carry their own costs, or that the host
community should get a say. One is mixed. One more, Chris Pappas of New
Hampshire, is on the record only for the House's near-unanimous vote on the
Ratepayer Protection Act, which we show but do not score. The other 21
winners have no record we could find and source, and they are shown that way
on the tracker rather than as neutral.

Only two candidates in the tracker had a record that leaned the other way,
toward building faster without a matching cost or community safeguard on the
record. Both were Republicans on a general election ballot, in Alaska and
Iowa, and both lost. Two races is too few to draw a conclusion from, and
other things were going on in this election.

A third, Michael Whatley in North Carolina, called opposition to data centers
"not organic" and backed tax breaks for developers. But his campaign also
told
[Spectrum News](https://spectrumlocalnews.com/nc/charlotte/news/2026/08/27/data-centers-roy-cooper-whatley)
that data centers should pay their own way with no costs shifted to
residential ratepayers, so we record him as mixed. He lost too. By the end
of the campaign, very few Senate candidates in either party were willing to
be on the record without some version of that promise.

## The seats that changed hands

Six of the nine flipped seats went to a candidate with a record on our page.

- **Texas: James Talarico.** In July he released a plan to
  [end the state sales-tax break for data centers, require closed-loop water systems, set federal minimum standards and let localities approve or reject projects](https://www.texastribune.org/2026/07/22/texas-james-talarico-data-centers-regulation-senate-2026/).
  His opponent, Ken Paxton, later put out his own plan that also backed
  repealing the exemption, as
  [FOX 7 Austin reported in September](https://www.fox4news.com/election/james-talarcio-ken-paxton-texas-data-center-plan).
  In Texas, both major candidates ended the race against the tax break.
- **Ohio: Sherrod Brown.** He ran ads against Jon Husted's record on
  developer tax breaks and
  [pledged to make data centers pay the full cost of their electricity](https://ohiocapitaljournal.com/2026/08/10/ohio-u-s-senate-candidates-offer-contrasting-visions-for-data-centers/).
- **North Carolina: Roy Cooper.** His campaign's position was that data
  centers must pay for all the energy they use with nothing passed to
  consumers. He, like his opponent, supported letting communities block a
  project,
  [per Spectrum News](https://spectrumlocalnews.com/nc/charlotte/news/2026/08/27/data-centers-roy-cooper-whatley).
  The same report noted that numerous data centers were built while he was
  governor.
- **South Carolina: Annie Andrews.** She ran on a two-year moratorium and
  local control,
  [WSOC-TV reported](https://www.wsoctv.com/news/local/data-center-debate-continues-south-carolina-after-andrews-victory/RMMHTFFSIBCJJCWXEIMGKWMPWI/).
  Her opponent was the largest general-election bet by AI-focused super
  PACs, at about $4.8 million,
  [according to Fortune's tally](https://fortune.com/2026/11/04/candidates-backed-by-ai-super-pacs-result/).
- **Maine: Troy Jackson.** He set conditions for data centers: union jobs,
  fair taxes, environmental protection, community engagement and covering
  their own power costs, as summarized in
  [Newsweek's survey of Senate candidates](https://www.newsweek.com/ai-data-center-war-where-democrats-republicans-in-key-senate-races-stand-12354265).
- **Iowa: Josh Turek.** This is the mixed one. He echoed local moratorium
  sentiment but published no data center platform we could find.

The other three flips, in Alaska (Mary Peltola), Kansas (Adam Hamilton) and
Mississippi (Scott Colom), went to candidates with no documented data center
position in our records. If you have a source,
[send it to us](/about.html).

## The seats that did not change hands

Several returning or newly elected senators in held seats are on the record
too:

- **Michigan: Abdul El-Sayed** published "terms of engagement" for data
  center proposals, including
  [protections meant to ensure projects do not raise electric rates](https://planetdetroit.org/2026/01/el-sayed-data-centers-senate/).
- **Minnesota: Peggy Flanagan** opposes major tax breaks for Big Tech and
  thinks the use of NDAs for data centers should be banned, according to a
  [Forum News Service rundown of candidates' positions](https://www.inforum.com/news/minnesota/where-do-minnesota-statewide-office-candidates-stand-on-data-centers).
- **Virginia: Mark Warner** signed on to the
  [Power for the People Act](https://www.warner.senate.gov/newsroom/press-releases/warner-sponsors-bill-to-ensure-virginians-arent-stuck-footing-the-bill-for-big-data-centers/),
  which would direct states to consider separate utility rate classes for
  data centers. **New Jersey's Cory Booker** is also a
  [cosponsor](https://www.booker.senate.gov/news/press/booker-van-hollen-colleagues-introduce-legislation-to-ensure-americans-arent-footing-the-bill-for-big-data-centers).
- **New Mexico: Ben Ray Luján** said data centers should not use drinking or
  agricultural water and should generate their own power, in a
  [KVIA voter guide](https://kvia.com/voter-guide-2026/new-mexico-senator-district-3/2026/10/05/ben-ray-lujan-candidate-for-new-mexico-senator/).
- **Florida: Ashley Moody**, the one Republican winner with a record here,
  [cosponsored the Senate Ratepayer Protection Act](https://www.moody.senate.gov/press-releases/senator-moody-cosponsors-legislation-to-protect-ratepayers-from-energy-consuming-data-centers/).

## How much the issue mattered

The NBC News exit poll found
[76% of voters opposed a new data center in their own community](https://www.nbcnews.com/politics/2026-elections/exit-polls),
and that group voted Democratic 65 to 34. Asked how much AI data centers
mattered to their vote for Congress, 23% said crucial and 33% said a major
factor.

It is a rating voters gave when asked about the issue
directly. A pre-election NBC poll found only 3% called AI data centers the
most important issue facing the country,
[as Reason noted](https://reason.com/2026/11/04/it-was-a-data-center-election-after-all/).
Both things are true: most voters do not want one nearby, and for most of
them it was not the main reason they voted the way they did.

## What a promise is worth

Nothing on this list is an action yet. A campaign plan is a press release.
The tracker separates the two on purpose, and the
[officials scorecard](/scorecard.html) is where votes and signed laws go.

The first test is already on the calendar. On Nov. 9 the outgoing Senate
[voted 73-25 to take up a permitting bill](https://www.aljazeera.com/news/2026/11/10/us-senate-advances-major-bill-boosting-energy-infrastructure)
that would make data center owners pay for the infrastructure built to
power them. That was a vote to begin debate, not final passage, and some
Democrats want to wait for the new Congress. The new senators are sworn in in
January.

## See also

- [2026 Senate winners](/senate-winners.html): every seat, every result,
  every cited position.
- [All 100 senators](/senators.html), including the ones who were not on
  this ballot.
- [Officials scorecard](/scorecard.html): what sitting officials have
  actually voted for.
- [Moratorium tracker](/moratoriums.html): what communities in these states
  have already passed.
""",
    },
    {
        "id": "week-in-review-2026-11-15",
        "art": "review",
        "section": "stories",
        "title": (
            "Week in Review: Minneapolis Passes Data Center Rules But Not a "
            "Ban, Oakland Extends Its Moratorium to 2027, and a Third "
            "Lawsuit Hits OpenAI's Georgia Project"
        ),
        "seo_title": "Week in review: Minneapolis, Oakland tighten DC rules",
        "date": _dt.date(2026, 11, 15),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Minnesota", "California",
                 "Missouri", "Georgia", "Texas", "Indiana", "New Hampshire",
                 "Colorado", "New Jersey", "community", "lawsuit"],
        "summary": (
            "Eight cities and counties landed in eight different places on "
            "the spectrum from outright ban to negotiated settlement this "
            "week. Minneapolis passed new data center rules but not the ban "
            "some residents wanted; Oakland extended its moratorium through "
            "2027; Springfield, Missouri's moratorium survived a developer's "
            "court challenge; and a third lawsuit, this one alleging "
            "racketeering, hit OpenAI's Project Camellia in Effingham "
            "County, Georgia. In North Texas, Fort Worth is still weighing a "
            "90-day pause while neighboring Westlake already settled its "
            "way to a cleared project. Plus: a 800-signature petition in "
            "Bow, New Hampshire, a second failed moratorium vote in Aurora, "
            "Colorado, and a push to block an air permit in South Brunswick, "
            "New Jersey."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days, what they mean
for communities. This week's theme is
local government actually deciding things: eight different cities and
counties landed in eight different places on the same spectrum, from
outright ban to negotiated settlement, often within days of each other.

---

### 1. Minneapolis passes data center rules — but the push for an outright ban failed

**What happened:** On Nov. 13 the Minneapolis City Council approved a new
ordinance setting rules for data centers in the city, according to
[FOX 9 Minneapolis-St. Paul](https://www.fox9.com/),
[CBS News](https://www.cbsnews.com/),
[MPR News](https://www.mprnews.org/) and
[KSTP](https://kstp.com/), which all reported the vote was narrow and that
the council stopped short of the full ban some residents and council
members had pushed for. The [Star Tribune](https://www.startribune.com/)
had reported a week earlier that the city was moving to "crack down" on
data centers broadly, and [kare11.com](https://www.kare11.com/) and
[GovTech](https://www.govtech.com/) covered the council's deliberations in
the days before the final vote.

**Why it matters:** Minneapolis already has an entry on our
[moratorium tracker](/moratoriums.html) — the city enacted a data center
moratorium in August, which gave the council time to write a permanent
ordinance rather than relying on a temporary pause. This week's vote is
what that moratorium time bought: standing rules, not a renewed pause and
not a ban.

**Context: "regulation" and "ban" are not points on the same scale.**
A moratorium stops new applications for a fixed window. An ordinance that
survives it can do one of three different things: ban data centers
outright, allow them with conditions (setbacks, noise limits, water-use
caps, zoning overlays), or do almost nothing. Minneapolis landed in the
middle — new conditions, no ban — which is a different outcome than either
a moratorium extension (see Oakland, next) or an outright prohibition.
"New regulations" in a headline can describe any of the three. See
the [Minnesota state page](/states/minnesota.html).

*Sources: [FOX 9 Minneapolis-St. Paul, Nov 10](https://www.fox9.com/);
[Star Tribune, Nov 9](https://www.startribune.com/);
[CBS News, Nov 13](https://www.cbsnews.com/);
[MPR News, Nov 13](https://www.mprnews.org/)*

---

### 2. Oakland extends its data center moratorium through 2027

**What happened:** The Oakland City Council voted unanimously on Nov. 11 to
extend the city's data center moratorium, according to
[NBC Bay Area](https://www.nbcbayarea.com/),
[KTVU](https://www.ktvu.com/),
[The Oaklandside](https://oaklandside.org/) and
[The Mercury News](https://www.mercurynews.com/). Outlets described the
length differently — The Oaklandside reported the new end date as October
2027, while the Mercury News called it a "10-month" extension and NBC Bay
Area described it as "nearly a year."

**Why it matters:** Oakland's original pause, which KTVU reported as a
45-day moratorium when the city first enacted it, was always going to
expire on its own. A council that wants more time to write permanent
rules — the same thing Minneapolis just did, above — has to vote to extend
it before that happens, in public, on the record. This is the second time
Oakland has had to do that.

**Context: a moratorium has an expiration date, and someone has to
renew it on purpose.** Our tracker flags any moratorium whose dated term has
lapsed as expired, because an expired pause no longer restricts anything.
The operative date is the end date in the ordinance, not the headline that
announced it, and a renewal has to reach the council's agenda before that
date arrives. See the
[California state page](/states/california.html) and the
[moratorium tracker](/moratoriums.html) for how to read an "effective
status."

*Sources: [NBC Bay Area, Nov 11](https://www.nbcbayarea.com/);
[KTVU, Nov 11](https://www.ktvu.com/);
[The Oaklandside, Nov 11](https://oaklandside.org/);
[The Mercury News, Nov 11](https://www.mercurynews.com/)*

---

### 3. Springfield, Missouri's moratorium survives a developer's court challenge

**What happened:** A developer identified in local coverage as Trent
Overhue sought a preliminary injunction to block Springfield's data center
moratorium, according to the
[Springfield Daily Citizen](https://sgfcitizen.org/), which reported on the
Nov. 6 hearing. A judge denied that request on Nov. 9, according to the
Springfield Daily Citizen and [KY3](https://www.ky3.com/). Separately, the
[Springfield News-Leader](https://www.news-leader.com/) reported a
developer had also asked a court to force the city to review data center
plans it says the moratorium has left in limbo.

**Why it matters:** Springfield enacted a 120-day moratorium over the
summer, already logged on our [moratorium tracker](/moratoriums.html). This
is the scenario every moratorium town eventually faces: a developer with
money on the line goes to court to try to lift the pause before it expires
on its own. Losing a motion for a preliminary injunction does not end that
lawsuit — it just means the moratorium stays in effect while the underlying
case continues.

**Context: "the judge ruled against the developer" is not the same
as "the city won."** A preliminary injunction is an emergency, temporary
order; denying one only means the judge didn't find grounds to pause the
moratorium while the case proceeds, not that the moratorium itself was
found lawful on the merits. A motion for a preliminary injunction, a motion
to dismiss and a final judgment are different stages with very different
stakes. See the [Missouri state page](/states/missouri.html).

*Sources: [Springfield Daily Citizen, Nov 6 & Nov 9](https://sgfcitizen.org/);
[KY3, Nov 10](https://www.ky3.com/);
[Springfield News-Leader, Nov 7](https://www.news-leader.com/)*

---

### 4. A third lawsuit hits OpenAI's Georgia data center — this one alleges racketeering

**What happened:** Effingham County, Georgia residents filed a third
lawsuit against OpenAI and county officials over the proposed Project
Camellia data center, according to [WTOC](https://www.wtoc.com/) and
[WJCL](https://www.wjcl.com/), which both reported the suit alleges fraud
and conspiracy and seeks damages. [The Georgia Virtue](https://www.thegeorgiavirtue.com/)
described the claims as including civil racketeering, and
[The Daily Signal](https://www.dailysignal.com/) also covered the filing.
Outlets disagree on the size of the underlying deal: WJCL reported it at
$20 billion, while [Data Center Dynamics](https://www.datacenterdynamics.com/)
put the project at $30 billion.

**Why it matters:** We covered the first two lawsuits over this project in
September, in
[Two Georgia Data Center Lawsuits in Five Days, and Neither One Argues the Project Is a Bad Idea](/blog/georgia-data-center-lawsuits-statesboro-effingham-2026) —
that piece's point was that the earlier suits were procedural (open
meetings, permitting process) rather than arguments against the project
itself. A racketeering and fraud claim is a different kind of lawsuit: it
alleges the deal itself, and the officials who approved it, were corrupt.
That is a materially heavier accusation than a skipped public notice.

**Context: when outlets disagree on a dollar figure, the underlying
filing is the authority.** We ran into the
identical problem with New Jersey's ban count in August — see
[Four Groups Counted New Jersey's Data Center Bans. They Got 37, 38, 50 and 69](/blog/new-jersey-ban-count-2026) —
where different outlets were counting different things and calling it one
number. A $20 billion and a $30 billion figure for the same project aren't
rounding error; one is probably citing a different scope (land and
buildings versus the full multi-year buildout). See the
[Georgia state page](/states/georgia.html) and the
[Project Camellia dossier](/projects/openai-project-camellia-effingham-ga.html).

*Sources: [WTOC, Nov 9](https://www.wtoc.com/);
[WJCL, Nov 9](https://www.wjcl.com/);
[Data Center Dynamics, Nov 12](https://www.datacenterdynamics.com/);
[The Daily Signal, Nov 11](https://www.dailysignal.com/);
[The Georgia Virtue, Nov 9](https://www.thegeorgiavirtue.com/)*

---

### 5. Two Tarrant County suburbs, two different outcomes: Fort Worth weighs a pause while Westlake clears its project

**What happened:** Fort Worth's data center advisory commission presented
the City Council with 19 recommendations on Nov. 11, according to
[WFAA](https://www.wfaa.com/) and the
[Fort Worth Report](https://fortworthreport.org/), as the council considers
a 90-day pause on new data center development —
[NBC 5 Dallas-Fort Worth](https://www.nbcdfw.com/) and
[CBS News](https://www.cbsnews.com/) both reported the proposed moratorium
length at 90 days. The city held its first public hearing on the question
on Nov. 12, per [Community Impact](https://communityimpact.com/). A few
miles away, the town of Westlake went the other direction: after Keller
and Westlake settled a lawsuit over the proposed Circle T Data Center on
Nov. 6 — CBS News and the
[Fort Worth Star-Telegram](https://www.star-telegram.com/) reported the
deal secures specific protections for Keller's neighboring residents —
Westlake's Town Council approved the development agreement on Nov. 13,
clearing the way for the project, according to WFAA and the
[Dallas Morning News](https://www.dallasnews.com/).

**Why it matters:** Fort Worth already has a "Proposed" entry on our
[moratorium tracker](/moratoriums.html); this week's recommendations and
hearing are the process that entry predicted continuing. Westlake shows the
other branch of that same decision tree: a lawsuit over a specific
project's impacts can end in a negotiated settlement that lets the project
proceed with conditions attached, instead of a moratorium that blocks it
outright. Both are live options in the same North Texas region at the same
time.

**Context: a settlement that "secures protections" is only as strong
as what's actually in the agreement.** Headlines about Westlake used words
like "protections" and "agreement," but none of the coverage we found
quotes the specific terms. What it requires, such as any water-use limits,
noise limits or buffer distance, and who enforces it, is in the development
agreement itself.
See our [ERCOT queue explainer](/blog/ercot-queue-explainer) for how a
project like this gets its power in the first place, and the
[Texas state page](/states/texas.html).

*Sources: [WFAA, Nov 11 & Nov 13](https://www.wfaa.com/);
[Fort Worth Report, Nov 11](https://fortworthreport.org/);
[NBC 5 Dallas-Fort Worth, Nov 10](https://www.nbcdfw.com/);
[Fort Worth Star-Telegram, Nov 6](https://www.star-telegram.com/);
[Dallas Morning News, Nov 13](https://www.dallasnews.com/);
[Community Impact, Nov 12](https://communityimpact.com/)*

---

### 6. Warrick County, Indiana tables its data center ordinance, calling it "vague"

**What happened:** Warrick County commissioners voted to table a proposed
data center ordinance for two weeks on Nov. 10, according to
[WNIN](https://www.wnin.org/), which reported commissioners called the
draft "vague." The [Courier & Press](https://www.courierpress.com/) and
[14 News](https://www.14news.com/) both confirmed the delay, and 14 News
reported the county's plan commission had responded to commissioners'
earlier disappointment over how an initial data center vote had gone.

**Why it matters:** Warrick County already enacted a pause on data center
development in August, per our [moratorium tracker](/moratoriums.html);
this ordinance was supposed to be the permanent rule that pause was buying
time to write. Tabling it isn't a rejection and isn't necessarily a delay
tactic by itself — but it does mean the county's own commissioners didn't
think the draft in front of them was specific enough to vote on.

**Context: "tabled" means neither passed nor killed, and the clock
still matters.** A tabled ordinance comes back for another vote — in this
case, in two weeks — and the underlying moratorium's own expiration date
doesn't pause itself to wait for it. In Warrick County, two dates now
matter: when the ordinance comes back up, and when the existing pause ends.
See the
[Indiana state page](/states/indiana.html).

*Sources: [WNIN, Nov 10](https://www.wnin.org/);
[Courier & Press, Nov 10](https://www.courierpress.com/);
[14 News, Nov 9](https://www.14news.com/)*

---

### 7. Also this week: a petition in New Hampshire, a second failed moratorium vote in Colorado, and a push to stop a New Jersey air permit

Three more results worth knowing about:

| Locality | State | Action | Status |
|--|--|--|--|
| Bow | NH | Petition for a town vote | Bow residents gathered more than 800 signatures on a petition asking town officials to put a data center moratorium to a town vote, and the town has scheduled a hearing on the request ([New Hampshire Union Leader](https://www.unionleader.com/), [Concord Monitor](https://www.concordmonitor.com/), [WMUR](https://www.wmur.com/), [NHPR](https://www.nhpr.org/)) |
| Aurora | CO | Moratorium rejected again; tax-incentive ban advances | Aurora's City Council rejected a renewed push for a data center moratorium for a second time this year, but advanced a separate ban on tax incentives for data centers — and state regulators said a major Aurora data center project may have violated state law ([Sentinel Colorado](https://sentinelcolorado.com/), [Denver Gazette](https://denvergazette.com/), [Colorado Public Radio](https://www.cpr.org/)) |
| South Brunswick | NJ | Lawmakers ask state to withhold an air permit | U.S. Rep. Bonnie Watson Coleman and State Sen. Andrew Zwicker asked the New Jersey Department of Environmental Protection to pause or withhold an air permit for the proposed Sentinel Data Center, after residents packed a public meeting to oppose the project ([TAPinto](https://www.tapinto.net/), [MercerMe](https://mercerme.com/), [Patch](https://patch.com/)) |

**Context: a rejected moratorium and a possible state-law violation
are two separate processes.** Aurora's council can keep voting down a
moratorium, but that vote has no bearing on whether the project itself is
complying with state law; those are enforced by different bodies on
different timelines. A pending regulatory question about a project (an air
permit, a water right, an interconnection filing) runs on its own track,
separate from whatever a council does or doesn't pass. See the
[Colorado state page](/states/colorado.html) and the
[PUC directory](/puc.html) for who actually regulates what.

---

### What to watch next week

- **Minneapolis** — whether the new ordinance's specific standards
  (setbacks, water, noise) show up in a project's next permit application
- **Fort Worth** — whether the City Council actually votes on the 90-day
  pause following this week's commission recommendations and public
  hearing
- **Effingham County, GA** — how OpenAI and the named county officials
  respond to the racketeering claim
- **Warrick County, IN** — what changes in the ordinance when
  commissioners take it back up in two weeks
- **Bow, NH** — whether the town's scheduled hearing results in a vote
  being placed on a ballot
- **Aurora, CO** — what, if anything, state regulators do about the
  possible violation Colorado Public Radio reported

---

*Every Sunday we cover the week's most important data center stories,
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-11-08",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Data Centers Lose Nearly Every Ballot Measure Nationwide, Georgia Flips Its Utility Board, and OpenAI Launches a Post-Election Charm Offensive",
        "seo_title": "Week in review: data centers lose at the ballot box",
        "date": _dt.date(2026, 11, 8),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "election", "Ohio", "Georgia",
                 "Texas", "Virginia", "New Jersey", "Maine", "Connecticut",
                 "Idaho", "PUC", "community", "money"],
        "summary": (
            "In Tuesday's elections, voters decided data-center ballot "
            "measures in roughly ten states and 41 local contests — the "
            "industry won one. Ohio's wave of local bans swept through "
            "Election Day and cost Vantage Data Centers a project in "
            "Oregon, Ohio; Georgia voters flipped control of the state's "
            "Public Service Commission; and Texas elected a governor who "
            "says she'll keep the state's data center moratorium going. "
            "OpenAI responded with a new policy framework promising more "
            "local input and a pledge to cover its own power costs. Plus: "
            "Bernie Sanders wants a national moratorium, and fresh bans in "
            "Maine, Connecticut and New Jersey."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days, what they mean
for communities. This week's roundup
covers Tuesday's elections, which touched nearly every story we have.

---

### 1. Voters rejected data centers almost everywhere they were on the ballot

**What happened:** On Nov. 3, voters in roughly ten states decided
data-center-related ballot measures spanning 41 local contests. The
data-center industry won exactly one of them, according to
[CNBC](https://www.cnbc.com/) and the
[Latin Times](https://www.latintimes.com/), which both published that tally
after results came in. [Mother Jones](https://www.motherjones.com/) counted
close to 40 towns that rejected data center projects outright, and
[Ballotpedia](https://ballotpedia.org/) had flagged the roughly ten-state
slate of measures before the vote. We first wrote about data centers
becoming a cross-partisan political liability back in August, in
[Data Center Opposition Just Became a National Political Force](/blog/data-center-midterms-politics-2026) —
this week is that prediction arriving all at once.

**Why it matters:** A single-digit industry win rate across 41 separate
local votes is not noise; it is the clearest national signal yet that
opposing a data center is no longer a fringe local-politics position. Every
council member and state legislator up in the next cycle saw these numbers
too.

**Context: a ballot-measure win is a mandate, not an ordinance.**
Voters approving a ban or a moratorium question tells elected officials what
residents want, but in most places it still has to be implemented or
re-passed as a specific ordinance with its own definitions, exemptions and
enforcement mechanism — the same gap we flagged in
[Pittsburg, California](/blog/week-in-review-2026-11-01) two weeks ago, where
a disputed definitions section nearly let a project through a pause voters
thought was airtight. After a ballot win, the next question is which
board writes the implementing ordinance, and when. See the
[moratorium tracker](/moratoriums.html) for how local actions turn into
enforceable rules.

*Sources: [CNBC, Nov 4](https://www.cnbc.com/);
[Latin Times, Nov 6](https://www.latintimes.com/);
[Mother Jones, Nov 5](https://www.motherjones.com/);
[Ballotpedia](https://ballotpedia.org/)*

---

### 2. Ohio's moratorium wave swept through Election Day — and cost Vantage a project

**What happened:** Local data center bans "passed easily" across Ohio on
Nov. 3, according to the
[Columbus Dispatch](https://www.dispatch.com/), and
[WYSO Public Radio](https://www.wyso.org/) reported voters across
southwest Ohio pushed back against both data centers and the politicians who
support them. Specific results piled up fast: Pataskala and the village of
Granville both passed bans, per the
[Newark Advocate](https://www.newarkadvocate.com/) (the Licking County,
Ohio paper — not to be confused with Newark, New Jersey, which had its own
data center news this week, below); Urbana voters recalled their mayor and
approved a ban in the same election, according to
[WDTN](https://www.wdtn.com/); and Upper Sandusky approved a ban citing
farmland and water concerns, per
[Brownfield Ag News](https://www.brownfieldagnews.com/). In Oregon, Ohio, a
Toledo suburb, voters approved a charter amendment restricting data centers
— known locally as Issue 25 — and
[WTVG](https://www.13abc.com/) reports Vantage Data Centers has said it will
not move forward with its project there as a result.

**Why it matters:** We counted 60 local Ohio moratorium actions in our
[September look at the state's wave](/blog/ohio-moratorium-wave-2026); this
week's results show the wave didn't crest, it kept building straight through
a statewide election. The Vantage withdrawal is also a rarer thing than most
of this week's headlines: a named operator confirming, on the record, that a
specific local vote actually stopped a specific project — not just a pause
while rules get written.

**Context: a citizen-passed charter amendment is harder to undo than
a council ordinance.** Oregon, Ohio's restriction took the form of a charter
amendment, which (unlike an ordinance a council adopted on its own vote)
generally can't be repealed or weakened by that same council without going
back to voters. The form a restriction takes changes who gets to undo it
later. See the
[Ohio state page](/states/ohio.html) and the
[moratorium tracker](/moratoriums.html).

*Sources: [Columbus Dispatch, Nov 6](https://www.dispatch.com/);
[WYSO, Nov 5](https://www.wyso.org/);
[Newark Advocate, Nov 4](https://www.newarkadvocate.com/);
[WDTN, Nov 4](https://www.wdtn.com/);
[Brownfield Ag News, Nov 6](https://www.brownfieldagnews.com/);
[WTVG/13abc, Nov 5](https://www.13abc.com/)*

---

### 3. Georgia flips its utility board, and OpenAI answers there first

**What happened:** Georgia voters handed Democrats control of the state's
Public Service Commission, according to
[The Daily Caller](https://dailycaller.com/) and
[WSB-TV](https://www.wsbtv.com/) — the same PSC listed in our own
[PUC directory](/puc.html) as the body that regulates Georgia Power. WSB-TV
reports the newly elected commissioner has said they support a data center
moratorium. Separately this week, OpenAI said it would begin testing a
"Grid Protectors" program that cuts its data centers' electricity draw during
peak demand, starting with up to 1 GW of capacity in Georgia, according to
[Tom's Hardware](https://www.tomshardware.com/) and
[FourWeekMBA](https://fourweekmba.com/).

**Why it matters:** The Public Service Commission — not the local zoning
board — is who approves Georgia Power's rate cases and decides whether
ordinary ratepayers help cover the cost of serving a new data center campus.
Flipping its majority changes the referee in that fight just as OpenAI is
making Georgia the test case for its own voluntary demand-reduction pitch.
We've covered Georgia data center fights before in
[our September look at Statesboro and Effingham County](/blog/georgia-data-center-lawsuits-statesboro-effingham-2026);
this is the state-level piece of the same story.

**Context: a state utility commission often carries more weight than a
zoning board.** A zoning board can deny a site plan; a PUC decides whether
the rest of a utility's customers subsidize the power line built for one.
Our [PUC directory](/puc.html) lists all 51 state regulators. See the
[Georgia state page](/states/georgia.html).

*Sources: [The Daily Caller, Nov 6](https://dailycaller.com/);
[WSB-TV, Nov 5](https://www.wsbtv.com/);
[Tom's Hardware, Nov 3](https://www.tomshardware.com/);
[FourWeekMBA, Nov 2](https://fourweekmba.com/)*

---

### 4. Texas elects a governor who promises to keep the moratorium going — and the spin starts immediately

**What happened:** Gina Hinojosa, elected Texas's next governor, said she
will keep the state's data center moratorium in place and pursue further
legislation, according to
[Data Center Dynamics](https://www.datacenterdynamics.com/) and
[KHOU](https://www.khou.com/).

**Why it matters:** Texas carries one of the largest pipelines of planned
data center capacity in the country, so a governor committed to an active
moratorium is a bigger lever than almost any single local vote this week.
Within days, at least one financial newsletter was already arguing the
market shouldn't worry much, framing Hinojosa as meaningfully different from
national moratorium advocates like Sen. Bernie Sanders (more on him below) —
a reminder that a campaign promise gets reinterpreted by interested parties
the moment the polls close.

**Context: a campaign pledge is not a bill.** "The governor supports
a moratorium" and "the legislature passed a moratorium extension" are
different facts, and only one of them is binding. Once a legislative session
opens, the binding record is the actual bill number and its committee
status, not the campaign-trail quote. See our
[Texas ERCOT queue explainer](/blog/texas-ercot-queue-freeze-2026) for how the
state's existing freeze actually works on the ground, and the
[Texas state page](/states/texas.html).

*Sources: [Data Center Dynamics, Nov 5](https://www.datacenterdynamics.com/);
[KHOU, Nov 7](https://www.khou.com/)*

---

### 5. OpenAI's post-election pivot: more local input, and a pledge to cover power costs

**What happened:** OpenAI laid out a new policy framework for its data
centers this week, according to
[Politico](https://www.politico.com/), which
[The New York Times](https://www.nytimes.com/) reports includes giving local
communities more say in siting decisions. [Yahoo Finance](https://finance.yahoo.com/)
reports the company also pledged to "pay the full cost of the electricity we
use," so that households near its facilities aren't billed for its draw on
the grid.

**Why it matters:** The complaint behind nearly every moratorium fight on
this page — that ordinary ratepayers end up subsidizing a hyperscaler's grid
hookup — is exactly what OpenAI is now promising, in public, to not do. That
is a notable public commitment from a frontier AI lab, and also exactly the
kind of pledge this site exists to track rather than take at face value.

**Context: a company pledge is not a filed rate-case stipulation.**
We've been here before. Our
[look at Microsoft's ratepayer pledge](/blog/microsoft-ratepayer-pledge-hypocrisy-2026)
found a gap between a company's public promise and what was actually on file
with regulators. OpenAI's pledge becomes binding only if it appears as an
actual rider or stipulation in an open rate case, not just a company blog
post. See the [PUC directory](/puc.html).

*Sources: [Politico, Nov 5](https://www.politico.com/);
[The New York Times, Nov 5](https://www.nytimes.com/);
[Yahoo Finance, Nov 6](https://finance.yahoo.com/)*

---

### 6. Virginia: "the midterms' other big loser"

**What happened:** [Politico](https://www.politico.com/) called data centers
the midterms' other big loser in Virginia, and
[WJLA](https://wjla.com/) reports Virginia voters backed candidates who ran
on stricter data center regulation.

**Why it matters:** Virginia hosts the largest concentration of existing
data centers in the country, so a political shift there carries more weight
than a similar shift almost anywhere else. We've been tracking Virginia's
decision calendar closely — see
[our September rundown of Loudoun's and Fairfax's votes](/blog/virginia-september-2026-decision-calendar)
and [Loudoun's pause vote](/blog/loudoun-pause-vote-2026) — and this week's
results mean the next round of those votes happens under different political
pressure than the last.

**Context: "backed stricter regulation" can mean several different
things.** A candidate's data center position usually bundles several
separate levers — siting authority, by-right approval repeal, ratepayer cost
allocation, water permitting — that don't all move together. See the
[Virginia state page](/states/virginia.html).

*Sources: [Politico, Nov 4](https://www.politico.com/);
[WJLA, Nov 5](https://wjla.com/)*

---

### 7. Also this week: Sanders calls for a national moratorium, and more local bans in Maine, Connecticut and New Jersey

Sen. Bernie Sanders and other top Democrats called for a "national data
center moratorium now" after this week's results, according to
[Quartz](https://qz.com/) and [CNBC](https://www.cnbc.com/). A federal
moratorium has no realistic path through Congress this session, but it
signals where part of the party wants to take this fight next.

Four more results to know about:

| Locality | State | Action | Status |
|--|--|--|--|
| 8 towns (incl. Scarborough) | ME | Local ballot bans | Eight more Maine towns adopted data center bans in Tuesday's lopsided local elections, including a unanimous Town Council ban in Scarborough ([Maine Monitor](https://www.themainemonitor.org/), [Maine Morning Star](https://mainemorningstar.com/), [WMTW](https://www.wmtw.com/)) |
| Cromwell and others | CT | Moratorium proposals spreading | Multiple Connecticut towns, including Cromwell, are moving toward local pauses on new data center applications; a statewide moratorium bill could be next ([CT Insider](https://www.ctinsider.com/)) |
| Unnamed district | NJ | Incumbent lost reelection | A sitting member of Congress whose district included a contested data center project lost reelection, according to [New Jersey Digest](https://newjerseydigest.com/) |
| Boise | ID | Emergency moratorium proposed | Mayor Lauren McLean proposed an emergency moratorium on mega data centers within city limits; two councilmembers have voiced support ([KTVB](https://www.ktvb.com/)) |

**Context: New Jersey's ban count shows how tallies diverge.** When we
tried to pin down New Jersey's statewide ban total in August, four
different groups published four different totals — see
[Four Groups Counted New Jersey's Data Center Bans. They Got 37, 38, 50 and 69](/blog/new-jersey-ban-count-2026) —
because they were counting different things. Any single "definitive"
count of this week's results depends in the same way on what exactly is
being counted.

---

### What to watch next week

- **Georgia** — what the newly elected PSC commissioner's stated support for
  a moratorium turns into once an actual docket is open
- **Georgia** — whether OpenAI's "Grid Protectors" demand-reduction pilot
  actually launches, and on what terms
- **Texas** — what legislation, if any, Governor-elect Hinojosa's office
  files once the legislature is back in session
- **Oregon, Ohio** — whether Vantage Data Centers' withdrawal is final, or
  whether the charter amendment draws a legal challenge
- **Boise, ID** — whether the City Council takes up Mayor McLean's emergency
  moratorium proposal
- **Connecticut** — whether a statewide moratorium bill actually gets filed

---

*Every Sunday we cover the week's most important data center stories,
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-11-01",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Charlotte Extends Its Data Center Pause to 2027, Aurora Fails to Ban Them Twice, and a Federal Judge Keeps a Pollution Suit Against Elon Musk's xAI Alive",
        "seo_title": "Week in review: Charlotte extends pause, Aurora fails",
        "date": _dt.date(2026, 11, 1),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "North Carolina", "Colorado",
                 "California", "Oklahoma", "Texas", "Mississippi",
                 "Pennsylvania", "water", "community", "oversight"],
        "summary": (
            "Charlotte's City Council unanimously extended its data center "
            "moratorium by 11 months, to October 2027, while Aurora, "
            "Colorado failed for the second time in two weeks to even bring "
            "a moratorium up for a vote, falling short of the supermajority "
            "its own rules require. Davidson County, North Carolina and "
            "San Antonio, Texas both rejected moratoriums in favor of "
            "permanent rules and case-by-case council approval instead, "
            "Pittsburg, California adopted a 45-day pause with a disputed "
            "scope, and Oklahoma City approved a rezoning under its own "
            "moratorium because the application beat the deadline. Plus: a "
            "federal judge refuses to let the Trump administration dismiss "
            "the NAACP's Clean Air Act lawsuit against Elon Musk's xAI, and "
            "three more fights move in Pennsylvania, Virginia and Iowa."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days, what they mean
for communities.

---

### 1. Charlotte unanimously extends its data center moratorium to October 2027

**What happened:** The Charlotte City Council voted unanimously on Oct. 26
to extend its data center moratorium by 11 months, pushing the pause to
Oct. 18, 2027, according to [WBTV](https://www.wbtv.com/) and
[Bisnow](https://www.bisnow.com/). The original 150-day pause, approved in
June, had been set to expire Nov. 5. Existing permits are unaffected; the
extension only blocks new applications. Council members said they need the
extra time to write rules covering neighborhoods, water and the electricity
grid, and [WUNC](https://www.wunc.org/) reports the council is also
counting on the General Assembly to pass statewide data center legislation
when it convenes next year.

**Why it matters:** This is Charlotte's second extension of a pause it
first adopted in June, and residents turned out again to ask for it,
according to [WFAE](https://www.wfae.org/). A city that keeps renewing its
own pause rather than letting it lapse is a city that still doesn't have
the zoning rules it set out to write five months ago — the moratorium is
buying time the council hasn't yet used.

**Context: a moratorium's value is what gets written during it, not
how long it lasts.** An extension is not a result on its own; it's a
deadline reset. What matters at the end of a pause is what specific
ordinance language exists, and when the public gets to comment on a
draft. Charlotte's council is explicitly waiting on the
state legislature, which means the city's own rules may not move until
well into 2027. See the
[North Carolina state page](/states/north-carolina.html) and the
[moratorium tracker](/moratoriums.html).

*Sources: [WBTV, Oct 27](https://www.wbtv.com/);
[Bisnow, Oct 27](https://www.bisnow.com/);
[WFAE, Oct 27](https://www.wfae.org/);
[WUNC, Oct 27](https://www.wunc.org/)*

---

### 2. Aurora, Colorado fails to pass a data center moratorium for the second time in two weeks

**What happened:** The Aurora City Council could not even bring a proposed
indefinite data center moratorium back up for a vote on Oct. 26, after an
effort to reconsider it fell short of the two-thirds majority required
under council rules, according to [Denver7](https://www.denver7.com/) and
the [Denver Gazette](https://www.denvergazette.com/). It was the second
rejection in as many weeks: the council had already voted down a narrower,
six-month version 6-5 earlier in October, with Mayor Mike Coffman casting
the deciding vote. Coffman has said he will bring the same resolution back
at the next regular meeting. The fight centers on a data center project
known as Trident, proposed by Vantage Data Centers, which has told the
council it is now looking at other sites, according to
[Colorado Politics](https://www.coloradopolitics.com/).

**Why it matters:** A council majority appears to want some form of pause
— the vote that failed to reach seven votes still had more members
supporting it than opposing it — but under Aurora's rules, a bare majority
isn't enough to even debate the measure again. Residents who packed the
chamber told the council afterward, "you failed us," according to
[CBS News Colorado](https://www.cbsnews.com/). Separately, the council did
approve new restrictions barring data centers from mixed-use office zones,
according to [Sentinel Colorado](https://sentinelcolorado.com/).

**Context: a council's procedural rules can decide an outcome before
the merits do.** Aurora's charter requires a supermajority to
reconsider a resolution that already failed once, which is why a measure
with more supporters than opponents still didn't get an up-or-down vote.
The threshold a council needs, whether a simple majority, a supermajority
or something else, can decide the outcome before any public comment is
heard. See the
[Colorado state page](/states/colorado.html) and the
[Aurora community page](/communities/aurora-co.html).

*Sources: [Denver7, Oct 26](https://www.denver7.com/);
[Denver Gazette, Oct 26](https://www.denvergazette.com/);
[Colorado Politics, Oct 26](https://www.coloradopolitics.com/);
[CBS News Colorado, Oct 28](https://www.cbsnews.com/);
[Sentinel Colorado, Oct 27](https://sentinelcolorado.com/)*

---

### 3. Davidson County, North Carolina rejects a moratorium and writes permanent rules instead

**What happened:** Davidson County commissioners voted 5-2 on Oct. 27 to
reject a proposed four-month data center moratorium and adopt new
development standards in its place, according to
[WFAE](https://www.wfae.org/) and [WUNC](https://www.wunc.org/). The rules
cover noise, water and power use, and environmental impacts for future
data center proposals in unincorporated parts of the county. Officials say
no applications have actually been filed yet — the county wrote the rules
ahead of any specific project. Commissioner Matt Mizell argued that setting
strict standards in advance would help the county avoid the fights that
have broken out in other communities after a project was already under
review.

**Why it matters:** This is the opposite sequencing from Charlotte's: a
county that never had a pending project chose to adopt permanent
regulation instead of a temporary pause. That's a legitimate path to the
same protections a moratorium buys, but it only works if the standards
adopted are actually specific and enforceable — "stricter rules" is only
as strong as what's written in the ordinance.

**Context: a rejected moratorium can still leave standards in place.**
"No moratorium" does not mean no rules. What decides the effect is whether
the ordinance text sets numeric limits (decibels, gallons, setback feet) or
just directs staff to "consider" impacts; the first is enforceable, the
second is a suggestion. See the
[North Carolina state page](/states/north-carolina.html).

*Sources: [WFAE, Oct 27](https://www.wfae.org/);
[WUNC, Oct 27](https://www.wunc.org/)*

---

### 4. Pittsburg, California approves a 45-day data center pause — but only for the project's unbuilt phases

**What happened:** The Pittsburg City Council voted unanimously to impose a
45-day moratorium on new data center development, effective immediately,
according to [NBC Bay Area](https://www.nbcbayarea.com/) and
[Local News Matters](https://localnewsmatters.org/). The pause targets
future phases of the Avaio data center project at the former Delta View
Golf Course; the project's first phase, approved in 2024, is unaffected.
Residents who have fought the project since last year said the pause
doesn't go far enough. A California Chamber of Commerce legal analysis
cited by Local News Matters argues the measure's definitions may not even
cover conventional (non-AI) data centers, a reading some residents dispute.

**Why it matters:** Pittsburg joins a growing list of Bay Area cities
pausing data center approvals, but the carve-out for the Avaio project's
already-approved first phase shows how a pause can coexist with a project
moving forward on the ground. The dispute over what the ordinance's own
definitions actually cover is a preview of a fight residents elsewhere are
likely to have once their own pause's text gets tested against a real
application.

**Context: a moratorium's reach depends on its definitions section.**
An ordinance that says "data center" without defining the term precisely
can be argued around by a company whose facility fits some other
description. See the
[California state page](/states/california.html) and the
[Pittsburg community page](/communities/pittsburg-ca.html).

*Sources: [NBC Bay Area, Oct 27](https://www.nbcbayarea.com/);
[Local News Matters, Oct 28](https://localnewsmatters.org/)*

---

### 5. Oklahoma City approves a data center rezoning under its own moratorium — because the application beat the deadline

**What happened:** The Oklahoma City Council voted 6-3 on Oct. 27 to
rezone land near I-40 and Frisco Road for Beltline Energy's data center
campus, according to [OKCFOX](https://okcfox.com/) and
[News9](https://www.news9.com/). The approval carries conditions on water,
electricity and noise, and requires a community benefits agreement before
any building permit can be issued. Mayor David Holt said the vote doesn't
contradict the city's own data center moratorium, in place since April and
running through year's end, because Beltline's application was filed
before the pause took effect. "I do not think that means that Oklahoma
City is open for business for data centers," Holt said, according to
OKCFOX, which also reports Holt asked the council to extend the moratorium
itself by six months.

**Why it matters:** Oklahoma City's moratorium already carried an
exemption for pending applications when it was adopted — this vote is that
exemption working as designed, not a loophole discovered after the fact.
Still, the city's moratorium never applied to this specific 6-3 vote at
all.

**Context: what a moratorium exempts is fixed on the day it's adopted.**
Grandfather clauses for applications already in the pipeline are common
and often reasonable, but they mean a "pause" can have a parallel track
running underneath it the whole time. The exemptions clause shows which
projects the pause will never actually touch. See the
[Oklahoma state page](/states/oklahoma.html) and the
[Oklahoma City community page](/communities/oklahoma-city-ok.html).

*Sources: [OKCFOX, Oct 27](https://okcfox.com/);
[News9, Oct 27](https://www.news9.com/)*

---

### 6. San Antonio skips a moratorium and instead requires council approval for every new data center

**What happened:** The San Antonio City Council voted Oct. 29 to pass on a
proposed moratorium on new data center development, choosing instead to
amend the city's zoning code, according to [KSAT](https://www.ksat.com/)
and the [San Antonio Report](https://sanantonioreport.org/). Under the new
rules, every new data center needs a specific-use authorization — meaning
each project goes before the Zoning Commission and then the full City
Council for case-by-case approval, rather than being approved by city
staff under existing zoning. The amendment also restricts new data centers
to land already zoned industrial or heavy commercial, and bars them from
the Edwards Aquifer Recharge Zone, the region's primary drinking-water
source.

**Why it matters:** This is the same choice San Antonio's council
previewed in August — most members favored a case-by-case approval
requirement over a blanket pause, according to the
[San Antonio Current](https://www.sacurrent.com/), because it lets the
council negotiate with each developer individually rather than freezing
the whole category. The aquifer recharge zone restriction is also notable
on its own: it's a water-specific limit written directly into zoning,
not a post-approval promise.

**Context: case-by-case council approval is a different tool than
a moratorium.** A moratorium stops everything for a fixed time; a
specific-use authorization requirement stops nothing on its own, but gives
the elected council a formal vote on every single future project,
indefinitely. See [our hidden-water-cost explainer](/blog/hidden-water-cost) for why
aquifer recharge zones matter, and the
[Texas state page](/states/texas.html).

*Sources: [KSAT, Oct 19](https://www.ksat.com/);
[San Antonio Report, Oct 25](https://sanantonioreport.org/);
[San Antonio Current, Aug 26](https://www.sacurrent.com/)*

---

### 7. Also this week: a federal judge keeps the NAACP's pollution lawsuit against xAI alive, and three more fights move

A federal judge in Mississippi ruled Oct. 19 that the Trump administration
can intervene in the NAACP's Clean Air Act lawsuit against Elon Musk's
xAI — but refused to let the administration dismiss the case outright,
according to [CNBC](https://www.cnbc.com/), [Jurist](https://www.jurist.org/)
and [Earthjustice](https://earthjustice.org/), which represents the
plaintiffs. The suit, covering gas turbines xAI ran without air permits at
its Southaven, Mississippi site near Memphis, had drawn a Justice
Department motion arguing only the EPA — not private citizens — can
enforce the Clean Air Act. Judge Debra Brown disagreed. A separate NAACP
request to shut the turbines down while the case proceeds is still
pending. We first covered xAI's unpermitted-turbine fight in our
[oversight-gaps roundup](/blog/oversight-gaps-agency-shopping-2026) in
July; this is the first court ruling testing whether that strategy survives
a lawsuit.

Three more fights to know about:

| Locality | State | Action | Status |
|--|--|--|--|
| Springdale / Allegheny County | PA | Residents rally ahead of county review | Springdale borough approved the project 5-2 with 19 conditions in Dec. 2025; the land-use decision now rests with Allegheny County, where a public comment period is still open |
| Chesterfield County | VA | Community forum | County and tech-company representatives took resident questions on data center impacts at an Oct. 28 public forum |
| Sioux County | IA | Ordinance vs. moratorium | County advanced a permanent data-center ordinance (25 MW cap, farmland and noise standards) toward a final vote; its existing one-year moratorium has not been confirmed lifted |

**Context: "approved" at one level of government doesn't mean
approved everywhere.** Springdale's borough council said yes to the data
center proposed there nearly a year ago, but the project still needs
Allegheny County's separate land-use sign-off — exactly the multi-layer
approval structure we've flagged before, and why residents are still
opposing a project some news coverage already treats as settled. See the
[moratorium tracker](/moratoriums.html) for every jurisdiction's current
status.

---

### What to watch next week

- **Aurora, CO** — whether Mayor Coffman's promised return of the
  moratorium resolution at the next regular council meeting fares any
  better against the two-thirds threshold
- **Oklahoma City, OK** — whether the council acts on Mayor Holt's request
  to extend the citywide moratorium by six months before it lapses Dec. 31
- **Allegheny County, PA** — the county's land-use decision on the
  Springdale data center, after residents' last-ditch push to block it
- **Sioux County, IA** — whether the board's proposed 25 MW ordinance
  clears a final vote, and what that means for its existing moratorium
- **Southaven, MS** — whether Judge Brown rules on the NAACP's pending
  request to halt xAI's turbines while the Clean Air Act case proceeds
- **San Antonio, TX** — how the first data center application tests the
  new specific-use authorization requirement in practice

---

*Every Sunday we cover the week's most important data center stories,
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "salix-iowa-google-mou-no-moratorium-2026",
        "art": "negotiation",
        "section": "stories",
        "title": "Salix, Iowa Says It Has No Data Center Moratorium. It Just Signed a Cost Deal With Google.",
        "seo_title": "Salix Iowa Google data center MOU, no moratorium",
        "date": _dt.date(2026, 10, 19),
        "author": "GridWatch AI",
        "tags": ["Iowa", "Salix", "Google", "MidAmerican Energy", "MOU",
                 "moratoriums", "annexation"],
        "summary": (
            "On Oct. 14 the Salix, Iowa council voted 3-2 to state that no "
            "data center moratorium exists, then 3-2 to approve an agreement "
            "under which Google pays up to $150,000 for the city's outside "
            "advisors. The land has not been sold and no rezoning has been "
            "filed. Here is what the agreement does and does not say."
        ),
        "body": """
On Wednesday, Oct. 14, the city council of Salix, Iowa (a Woodbury County town near Sioux City) took two votes on a possible Google data center. [KTIV reported](https://www.ktiv.com/2026/10/15/salix-council-clarifies-no-data-center-moratorium-place-approves-mou-with-google/) that the council first voted 3-2 on a resolution stating it has not adopted a data center moratorium, and then voted 3-2 to approve a memorandum of understanding (MOU) with Google. The article does not say how individual members voted.

This is a small, early-stage step, and it is easy to over-read in either direction. This post sets out what is documented, what the MOU actually commits the city to, and what is still undecided.

## How a moratorium that wasn't became a vote

The site at issue is roughly 900 acres of farmland northeast of town. On Aug. 3, MidAmerican Energy sent a letter to Salix officials naming Google as a prospective customer. [KTIV's account of the letter](https://www.ktiv.com/2026/08/03/google-considering-data-center-salix-iowa-according-midamerican-energy/) quotes MidAmerican saying: "This is not a project announcement, development agreement or request for approval." As of that date, no rezoning request or development application had been filed.

The moratorium confusion came from the council's own meetings. [Hoodline](https://hoodline.com/2026/10/salix-council-flip-flops-on-data-center-ban-then-strikes-deal-with-google/) reports the council first voted 3-2 to have its attorney draft a one-year moratorium, then later voted against a 12-month moratorium. [KTIV reported](https://www.ktiv.com/2026/08/22/salix-moves-dismiss-annexation-lawsuit-data-center-moratorium-fails/) that Councilmember Gene Monk believed a July motion of his had already created a one-year moratorium, while the mayor said it had not. KTIV also reported that a Google representative appeared to believe a moratorium was in place and said a data center could not be built currently because the municipal code has no data center ordinance.

The August vote is documented. [Iowa Public Radio reported](https://www.iowapublicradio.org/ipr-news/2026-08-21/salix-data-center-moratorium-fails) that the council rejected a year-long pause 3-2 on Aug. 20. Councilmember Denise Burkhart voted no, saying "It may not be right for us, but we're not going to know until we ask the questions." An earlier Aug. 12 meeting had been postponed after the city received death and terroristic threats on social media, according to the same report.

The Oct. 14 resolution closed the question. Mayor Kevin Nelson said, per KTIV: "there is no moratorium on data centers in Salix."

## What the Google MOU says

According to [KTIV's report of the Sept. 30 special meeting](https://www.ktiv.com/2026/10/01/salix-city-council-discusses-memorandum-understanding-with-google/) and the [Oct. 15 report](https://www.ktiv.com/2026/10/15/salix-council-clarifies-no-data-center-moratorium-place-approves-mou-with-google/), the terms are:

- **Google pays for the city's advisors.** Google covers the cost of independent advisors the city hires to study the project's impact, capped at $150,000, with invoices paid within 30 days.
- **Study topics.** Water and wastewater, threatened and endangered species, traffic, and noise.
- **Three-month term.** Hoodline reports the agreement expires three months after its effective date. At the Sept. 30 meeting, city attorney Nathan Overberg and Google representative Trent Fellers said the length and the dollar amount could both be extended or increased.
- **A moratorium ends the payments.** If the council imposes a moratorium, Google's payments stop immediately. Overberg said the city would owe Google no refund if it ends the deal early.
- **Aquifer.** Google said it will not draw cooling water from the Dakota Aquifer. That is Google's statement, not a term the reporting shows is written into the MOU.
- **A site tour.** Google offered a tour of its existing data center in Papillion, Nebraska for council members and residents. No date has been set.

Two things follow from that list. Reimbursed independent advisors are a real benefit to a small town that would otherwise be reviewing a hyperscale project on its own budget. And the moratorium clause means a future council that wants to pause the project loses the funding for its own advisors at the moment it acts. Whether that matters depends on how the city weighs it; the reporting does not say that anyone objected to the clause specifically. We could not obtain the MOU text itself, so these terms are as reported by the press; the signed document is a city record.

## What is still undecided

- **The land has not been sold.** Mayor Nelson told KTIV the same six or seven families who owned the land last year still own it, and that "until they sign on the dotted line and actually buy it, then no project can proceed." He described the project as "still very much up in the air."
- **No rezoning has been filed.** Iowa Public Radio reports the annexed farmland would first need to be rezoned before a data center could be built. Hoodline, citing DatacenterDynamics, says no rezoning request or development application had been filed as of its publication.
- **An ordinance is being drafted.** [KTIV reported](https://www.ktiv.com/2026/09/10/salix-ia-city-leaders-discuss-data-center-ordinance-future-conversations-with-google/) that at its Sept. 9 meeting the council began work on a data center ordinance. Burkhart proposed listing the council's concerns and desired provisions and sending them to SIMPCO, the regional planning council, to draft the ordinance, with town halls to follow for public input.
- **The annexation is being challenged.** Iowa Public Radio reports Woodbury County is challenging the April annexation in court, arguing the city failed to properly notify residents and included property that does not border city limits. KTIV reported that the city filed a motion to dismiss. Overberg said at the Sept. 30 meeting that current lawsuits do not affect the MOU. Separately, Woodbury County's own June moratorium covers only unincorporated areas, so it does not apply inside Salix.

## Where it stands

Salix spent two months disputing whether a moratorium existed before the Oct. 14 resolution settled it. The town's code still has no data center provisions, which was the Google representative's own point, and an ordinance is only being drafted. The land has not been sold, and the mayor says no project proceeds without a sale.

None of this is an approval of a data center. It is a council choosing to study first, with the developer paying part of the bill and the political option of a moratorium still open at a price.

*See also: [Salix, IA community briefing](/communities/salix-ia.html) · [Iowa state page](/states/iowa.html) · [Moratorium tracker](/moratoriums).*
""",
    },
    {
        "id": "data-center-developer-lawsuits-moratorium-bans-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Developers Are Suing Towns That Ban Data Centers. Here Is What the Cases Say.",
        "seo_title": "Data center developer lawsuits against moratoriums 2026",
        "date": _dt.date(2026, 10, 9),
        "author": "GridWatch AI",
        "tags": ["lawsuits", "moratoriums", "zoning", "legal",
                 "Texas", "New Jersey", "Ohio", "Kentucky", "Michigan",
                 "Rhode Island", "Arizona", "Kansas"],
        "summary": (
            "At least eight data center developers have filed lawsuits "
            "against local moratoriums and bans in 2026. One Texas county "
            "rescinded its moratorium within two weeks of being sued for "
            "$100 million. Others are fighting back. The cases are drawing "
            "a practical line between bans that hold and bans that fold."
        ),
        "body": """When a town passes a data center moratorium, the next step is
increasingly a lawsuit. At least eight developers have filed legal challenges
against local bans and pauses in 2026 alone, spanning Texas, New Jersey, Ohio,
Kentucky, Michigan, Rhode Island, Kansas, and North Carolina. Some communities
have held firm. One folded in two weeks. The outcomes are starting to reveal
what makes a moratorium legally defensible — and what makes it vulnerable.

## The lawsuit that worked in two weeks

Hill County, Texas, passed a
[one-year moratorium](https://kwtx.com/2026/05/28/illegal-under-texas-law-data-center-developer-files-lawsuit-against-hill-county-moratorium/)
on data centers and large energy projects on May 12. RCM Hill, LLC, the
developer behind Project Aquila — a planned 1,235-megawatt campus on more
than 800 acres — filed suit in federal court in Waco, seeking
[$100 million in damages](https://sanangelolive.com/news/san-angelo/2026-06-08/texas-county-rescinds-data-center-moratorium-after-100m-lawsuit).

The developer's argument was narrow and specific: Texas counties lack broad
police powers and may only exercise authority expressly granted by state law.
No Texas statute authorizes a countywide moratorium on data centers. The suit
called the moratorium "ultra vires" — beyond the county's lawful authority —
and alleged Fifth Amendment takings violations.

Hill County's own attorney had
[warned commissioners](https://kwtx.com/2026/05/28/illegal-under-texas-law-data-center-developer-files-lawsuit-against-hill-county-moratorium/)
that the action was legally questionable before the 3–2 vote. Three
commissioners voted for it anyway. Two weeks later, on June 4, the
commissioners court
[unanimously rescinded the moratorium](https://sanangelolive.com/news/san-angelo/2026-06-08/texas-county-rescinds-data-center-moratorium-after-100m-lawsuit)
and replaced it with a developer checklist that County Judge Shane Brassell
said derives authority from various state statutes.

Brassell called the moratorium a success even after rescinding it: "Some
projects that were less desirable, as far as maybe not the most honest — they
left the county." Whether that framing survives a $100 million damages claim
that remained unresolved at the time is another question.

## The pattern: file an application, then sue

Several of the 2026 lawsuits follow the same playbook. A developer files a
zoning application or site plan, the community passes a ban, and the developer
argues the application should be reviewed under the rules that existed when
it was submitted.

In **Cave City, Kentucky**, Kentucky Industrial Alliance LLC
[submitted a proposal](https://www.wbko.com/2026/06/09/developer-sues-cave-city-over-data-center-zoning-moratorium/)
for roughly 380 acres on May 11. The city held two special meetings on May 18
and 20 and enacted a 12-month moratorium. The developer sued on June 8,
arguing its application must be reviewed under the zoning rules in place
on May 11.

In **Smithfield, Rhode Island**, Hanton City Investments LLC
[filed its development application](https://www.oceanstatemedia.org/technology/proposed-data-center-still-looms-over-smithfield-even-after-town-council-enacts-ban)
on May 4 — one day before the town council voted 4-1 to ban data centers.
The developer's attorney stated that "the fact that the application was filed
before the effective date of the moratorium is an important factor." The town's
planning director countered that the project would require a use variance,
which carries a high threshold.

In **Wixom, Michigan**, developer Wixom Industrial One
[filed suit in U.S. District Court](https://whmi.com/news/article/developer-sues-city-of-wixom-over-data-center-moratorium)
on August 7, alleging the city used the developer's own site plan for a
519,400-square-foot data center campus to draft restrictive ordinances that
would block any data center. The developer argues the property was already
zoned for the intended use.

## New Jersey: the first state-level test

In **Andover Township, New Jersey**, National Land Developers LLC
[filed suit in Superior Court](https://wrnjradio.com/developer-files-lawsuit-challenging-andover-township-data-center-ordinance/)
on July 10 after the township classified data centers as a prohibited use
throughout the municipality. The developer has an interest in property at
248 Stickles Pond Road within the Route 206 Economic Development Zone.

The [New Jersey Monitor reported](https://newjerseymonitor.com/2026/08/20/nj-data-center-bans-courts/)
that the developer's complaint attributed local bans to "public hysteria,"
framing the lawsuit as a test of whether New Jersey municipalities have the
authority to prohibit data centers entirely. The township's motion to dismiss
was heard on October 7. The Andover case could set precedent for the dozens
of New Jersey municipalities that have passed or are considering data center
restrictions.

## The think-tank angle: Pima County

Not every legal threat comes from a developer with a specific project. In
**Pima County, Arizona**, the Goldwater Institute — a libertarian public policy
organization —
[declared the county's 120-day moratorium illegal](https://www.kjzz.org/fronteras-desk/2026-09-29/goldwater-institute-says-pima-county-data-center-moratorium-is-illegal-facilities-arent-a-threat)
on September 29, citing two state laws.

Jon Riches, the institute's vice president for litigation, argued that
Arizona's Title 11 permits moratoria only when a local authority can prove
the development creates an "imminent threat," and that a framework published
by the county's health department and Johns Hopkins University "admits
empirical evidence is lacking" to prove data centers harm public health.
He also cited Proposition 207, which protects against regulations that harm
property values.

Supervisor Jennifer Allen responded that Title 11 allows a pause when existing
zoning is inadequate to protect public health, and that the framework is
an internal assessment tool, not an admission of harmlessness. The Goldwater
Institute said it may represent affected property owners if a case materializes.

## Wilmington: when the city's own process is the problem

In **Wilmington, Ohio**, the legal trouble ran the other direction. Residents —
not the developer — sued the city over Amazon's proposed $4 billion data center
on 471 acres south of downtown.

A federal judge
[ordered the city to redo three zoning ordinances](https://www.wyso.org/news/2026-07-24/federal-judge-wilmington-has-to-redo-key-steps-to-consider-amazon-data-center-proposal)
after finding Wilmington violated Ohio's public notification requirements:
hearings required 30 days' published notice and 20 days' mailed notice to
adjacent property owners. The judge also ruled the planning commission had
improperly prevented public comment and expert testimony at its meetings.

Then, in September, the
[Ohio Supreme Court struck down a citizen initiative](https://www.fox19.com/2026/09/19/wilmington-data-center-opponents-lose-bid-november-ballot-measure/)
that would have let residents sue data centers for zoning violations, ruling
that only the state legislature can authorize such lawsuits. The court voted
20–18.

Wilmington illustrates both sides of the legal risk: a city that cuts corners
on procedure can have its own approvals overturned, but residents who try to
create new enforcement tools can be blocked by state law.

## Emporia: the ballot-measure fight

In **Emporia, Kansas**, the legal battle landed on the question of whether
voters get a say at all. Residents
[submitted a petition](https://www.wibw.com/2026/07/08/emporia-group-submits-nearly-1400-signatures-halt-digital-campus-or-put-vote/)
with nearly 1,400 signatures to prohibit high-impact data centers. The
signatures were certified in July.

Rather than decide the petition's validity itself, the city commission
[filed a declaratory judgment action](https://www.emporiagazette.com/free/article_5954c203-7b57-4294-a74a-8bd05ea6c54b.html)
asking a court whether zoning decisions can be enacted through citizen
initiative under Kansas law. A Lyon County District Court judge ordered the
city to put the question on the November 3 ballot — though the ordinance
cannot take effect while litigation continues.

## What the cases show

Across the 2026 lawsuits, the same five factors keep shaping the outcome:

1. **State police powers.** Hill County lost because Texas counties have
   limited authority. A municipality in a home-rule state has broader powers
   than an unincorporated county in a Dillon's Rule state.

2. **The stated public health or safety basis.** The Goldwater Institute's
   challenge in Pima County targets the gap between the county's stated
   concern and its evidence.

3. **Procedure.** Wilmington's ordinances were invalidated not because of
   what they said but because the city skipped public notice requirements.

4. **The timing of applications.** Cave City's and Smithfield's developers
   filed applications just before the bans took effect, and both developers
   point to the filing date.

5. **Defense costs.** Andover Township told residents it "intends to
   vigorously defend" the lawsuit, and a defense carries legal fees.

The moratorium wave is real — our [tracker](/moratoriums) now counts more than
780 active data center moratoriums across the United States. The lawsuit wave
that follows it is real too.

---

*See also: [Moratorium tracker](/moratoriums) for the full registry, and your
[state page](/states) for local context.*
""",
    },
    {
        "id": "amazon-built-together-1-billion-data-center-communities-2026",
        "art": "money",
        "section": "stories",
        "title": "Amazon Pledged $1 Billion to Data Center Communities. Here Is What the Number Actually Means.",
        "seo_title": "Amazon Built Together: $1B pledge vs $276B in data centers",
        "date": _dt.date(2026, 10, 2),
        "author": "GridWatch AI",
        "tags": ["Amazon", "AWS", "NDAs", "community benefits", "moratoriums",
                 "Indiana", "North Carolina", "Virginia", "Built Together"],
        "summary": (
            "AWS announced a $1 billion, five-year community investment "
            "program called Built Together alongside a promise to stop "
            "requiring NDAs from local governments. The headline is large. "
            "The math, measured against Amazon's own capital spending and "
            "the tax breaks it already claims, is not."
        ),
        "body": """On October 2 Amazon Web Services announced
[Built Together](https://www.usnews.com/news/top-news/articles/2026-10-02/amazon-to-invest-1-billion-over-five-years-in-us-data-center-communities),
a five-year, $1 billion community investment program for the towns and
counties where it builds data centers. The same announcement said AWS will
stop requiring nondisclosure agreements from local governments before sharing
project details. CEO Matt Garman said the company intends to "share
information about its plans as early as possible, listen to community
concerns, and let residents engage as projects progress."

The pledge comes three days after Representative Jamie Raskin, the top
Democrat on the House Judiciary Committee,
[sent Amazon a letter](https://democrats-judiciary.house.gov/sites/evo-subsites/democrats-judiciary.house.gov/files/evo-media-document/2026-09-29-raskin-to-jassy-amazon-re-data-center-ndas.pdf)
requesting information about NDA practices with local officials, and amid a
wave of community opposition that our own tracker now counts at more than 780
active data center moratoriums nationwide.

## What Built Together promises

The program's commitments, as AWS described them:

- **Community college tuition** covering fees not met by financial aid for an
  estimated 300,000 students over five years.
- **Trade certification centers** expanded from three sites today to 25 by
  2028, with a target of training 100,000 workers annually.
- **Energy efficiency upgrades** for more than 30,000 homes and 300 schools
  and public buildings.
- **Flexible local grants** for priorities that communities themselves help
  direct.
- **Water positive by 2030** across all data centers, meaning AWS would return
  more water than it uses. The company says it is 75 percent of the way there.
- **Lower-emission backup generators** at new sites.

AWS also said it would publish its energy and water usage annually and pay
enough for power to keep local electricity bills from rising.

## The math behind the headline

A billion dollars is a large number in isolation. It is a smaller number next
to Amazon's own disclosures.

Amazon told investors it spent **$276 billion** on data center infrastructure
between 2011 and 2025, and expects **$220 billion** in capital expenditures
in 2026 alone. Built Together's $1 billion over five years works out to
**$200 million a year** — less than a tenth of one percent of a single year's
capex budget.

The comparison gets sharper at the state level.
[Hoodline reported](https://hoodline.com/2026/10/amazon-drops-data-center-secrecy-deals-pledges-1b/)
that Amazon claimed **$561 million in sales tax exemptions** for its Indiana
data centers in 2025 alone — nearly three times Built Together's annual
nationwide commitment. The program does not include a pledge to stop seeking
those exemptions.

In Richmond County, North Carolina, where AWS is building a $10 billion,
21-building campus, environmental groups
[filed legal challenges](https://www.opb.org/article/2026/10/02/amazon-to-invest-dollar1b-into-data-center-communities-amid-backlash-against-data-center-rollouts/)
in September over air quality permits for nearly 600 diesel backup generators
on site. Built Together does not address the permitting disputes already
under way.

## The NDA reversal matters more

The decision to stop requiring NDAs from local governments may be the more
significant half of the announcement. A University of Mary Washington study
found that in 25 of 31 Virginia localities with existing or proposed data
center projects, local officials had signed nondisclosure agreements with
developers. Microsoft dropped its own data center NDAs earlier in 2026, and
Pennsylvania, Massachusetts and Delaware all issued executive orders
restricting the practice this year.

NDAs are not a side issue. When a council member cannot tell constituents what
has been proposed in their own town, the three-week window between a project's
public filing and its zoning vote — the window this site exists to serve —
shrinks to zero. Ending NDAs does not guarantee transparency, but it removes
the legal barrier that made transparency impossible.

## What the announcement does not specify

AWS did not say how the $1 billion will be divided among its data center
markets, so the national total says little about the commitment in any single
county. The program also does not address the state tax incentives Amazon
already claims, such as the $561 million in Indiana sales tax exemptions in
2025, which are public record. And the NDA change was announced as a national
company policy, not as a binding agreement with any individual planning board.

Built Together is the first time a hyperscaler has put a dollar figure on
community investment at this scale. Whether the figure is large enough to
change the economics of a data center deal in any individual community depends
on local numbers the announcement does not provide.

---

*Sources:
[Reuters via U.S. News](https://www.usnews.com/news/top-news/articles/2026-10-02/amazon-to-invest-1-billion-over-five-years-in-us-data-center-communities),
[OPB / AP](https://www.opb.org/article/2026/10/02/amazon-to-invest-dollar1b-into-data-center-communities-amid-backlash-against-data-center-rollouts/),
[Hoodline](https://hoodline.com/2026/10/amazon-drops-data-center-secrecy-deals-pledges-1b/),
[The Hill](https://thehill.com/policy/technology/6126145-amazon-investment-data-center-communities-energy-water-costs/),
[Raskin letter (PDF)](https://democrats-judiciary.house.gov/sites/evo-subsites/democrats-judiciary.house.gov/files/evo-media-document/2026-09-29-raskin-to-jassy-amazon-re-data-center-ndas.pdf).
Moratorium count from the [GridWatch AI tracker](/moratoriums).*
""",
    },
    {
        "id": "when-the-moratorium-ends-augusta-birmingham-roswell-2026",
        "art": "review",
        "section": "stories",
        "title": "Three Southern Cities Let Their Data Center Moratoriums End. Here Is What They Wrote Instead.",
        "seo_title": "When a data center moratorium ends: Augusta, Birmingham",
        "date": _dt.date(2026, 9, 30),
        "author": "GridWatch AI",
        "tags": ["Georgia", "Alabama", "Ohio", "Augusta", "Birmingham",
                 "Roswell", "Pierce Township", "moratoriums", "zoning"],
        "summary": (
            "In September, moratoriums in Augusta, Georgia, Birmingham, Alabama and"
            " Roswell, Georgia all came to an end. Each city replaced its pause "
            "with permanent rules, but the rules are not alike, and Augusta's "
            "passed by a single vote. What they cover, and how they differ."
        ),
        "body": """A moratorium is a clock, not a decision. It stops applications
for a set period so a town can write rules, and when the clock runs out, the
rules written in the meantime are what a developer will actually face. This
month three Southern cities reached the end of that clock, and each one
replaced its pause with a permanent ordinance.

The three ordinances show how much a set of rules can vary, how close the
final vote can be, and which projects were never covered by the pause in the
first place.

## Augusta, Georgia: 6-5, and the pause is over

Augusta's commission voted 6-5 on Tuesday, September 15 to adopt data center
rules, ending what [The Augusta Press](https://theaugustapress.com/augusta-data-center-ordinance-passes-6-5/)
called "an almost three-month moratorium." The paper reports that some
commissioners said that wasn't long enough.

The pause had already been extended once. On July 21, when it was set to
expire, [WRDW reported](https://www.wrdw.com/2026/07/21/augusta-leaders-extend-moratorium-new-data-centers/)
that a motion to extend it by 90 days or more failed on a 5-5 tie. Commissioners
then unanimously approved a 60-day extension on the condition that three
public hearings be held at community centers first. The same report notes
that the moratorium never applied to two projects already under construction:
a data center near the Haynes Station neighborhood and the QTS campus on
Gordon Highway.

[WRDW's summary](https://www.wrdw.com/2026/09/09/augusta-releases-final-draft-proposed-data-center-ordinance/)
of the 29-page final draft, released on September 9, says it would:

- bar data centers from residential and agricultural areas, and allow them in
  heavy industrial, light industrial, general business and mixed-use zones
  only after a public hearing and Augusta Commission approval;
- sort facilities into five size classes, ranging from accessory rooms under
  2,000 square feet to campuses of 500,000 square feet or more;
- require a 500-foot buffer from homes and farmland, reduced to 300 feet if
  the developer builds a berm that blocks the view, and at least 100 feet
  from roads;
- cap noise at the property line at 65 decibels by day and 60 at night;
- require closed-loop cooling and prohibit private wells as a water source;
- encourage, but not require, community benefits agreements.

Those figures come from the draft as WRDW described it. We could not confirm
from an open source whether commissioners amended any of them before the
vote, so the adopted text may differ.

The five no votes were not a formality. Commissioner Jordan Johnson told
[Augusta CEO](https://augustaceo.com/news/2026/09/augusta-commissioner-says-new-data-center-regs-do-not-go-far-enough/)
that the ordinance "lacks additional protections from communities where these
data centers will call home."

## Birmingham, Alabama: the rules were passed three months early

Birmingham handled the timing differently. The council voted on March 3 to
stop accepting applications for data centers over 20 megawatts for six
months, [according to WBRC](https://www.wbrc.com/2026/03/04/birmingham-city-council-votes-pause-new-data-center-applications-six-months/).
Nebius had filed its application for an AI facility before that vote, so its
project was exempt.

On April 28, the council [delayed its vote on the draft rules](https://www.wbrc.com/2026/04/28/birmingham-city-council-delays-vote-data-center-rules-neighbors-push-more-safeguards/)
after residents asked for more. Ryan Anderson of the Southern Environmental Law
Center told the council the group supported a 1,000-foot setback over the proposed
500 feet, and neighbors pressed for tighter lighting rules. Six weeks later,
on June 9, the council passed the regulations 6-3 after a public hearing that
ran nearly three hours, [the Birmingham Times reported](https://www.birminghamtimes.com/2026/06/birmingham-city-council-votes-6-3-to-pass-new-regulations-for-data-centers/).
The rules took effect when the moratorium lifted. The paper lists these
requirements:

- a 500-foot setback from residential and urban neighborhood districts (the
  1,000 feet residents asked for was not adopted), and 1,000 feet from
  high-capacity transit facilities;
- a five-acre minimum lot;
- closed-loop cooling, with water use limited to what a similarly sized
  office building would use;
- no onsite gas turbines and no diesel generators running around the clock;
  solar, fuel cells and batteries are allowed;
- acoustical walls, plus noise studies before and after construction;
- notice by certified mail to every property owner within 500 feet.

Birmingham's approach avoided what happened in Augusta, where the rules were
voted on in the final days of an extension. Birmingham finished its rules
with three months of the pause still left. The trade-off is that the rules
were locked in before anyone could see how they worked in practice.

## Roswell, Georgia: unanimous, with less on the public record

Roswell adopted an emergency moratorium unanimously on January 12. It was
[extended twice](https://roswellconnections.com/datacenters/), first to
June 26 and then to September 20, while staff wrote a 27-page white paper and
the Planning Commission held a public hearing. On August 10 the council
approved the resulting code amendment 5-0, [according to the city's own
recap](https://roswellconnections.com/mayor-and-council-meeting-recap-aug-10-2026/).
The amendment defines "data centers" and sets standards for noise, water and
energy consumption.

That recap does not list the actual numbers, and we could not find an open
source that does. Roswell shows a common gap. The vote gets covered, but the
specific standards are only in the adopted ordinance itself. We found no
report of a further extension after September 20.

## The other way a moratorium ends

Letting a pause expire into permanent rules is one option. The other is to
extend it. On September 9, trustees in Pierce Township, Ohio extended their
zoning moratorium on data center uses until May 31, 2027, [FOX19
reported](https://www.fox19.com/2026/09/10/pierce-township-trustees-rule-out-data-center-extend-zoning-moratorium/).
FOX19 also reported the trustees' statement: "We are not considering a data
center at any site in Pierce Township." Their zoning commission is reviewing
the code in the meantime.

Neither approach is automatically better. An extension buys time, but Augusta
shows that commissions can split on how much time they are willing to add. A
permanent ordinance ends the uncertainty, but it also sets a standard the
next applicant only has to meet.

## See also

- [Augusta, GA community briefing](/communities/augusta-ga.html)
- [Birmingham, AL community briefing](/communities/birmingham-al.html)
- [Roswell, GA community briefing](/communities/roswell-ga.html)
- [Pierce Township, OH community briefing](/communities/pierce-township-oh.html)
- [Moratorium tracker](/moratoriums.html)
""",
    },
    {
        "id": "vineland-dataone-fine-order-2026",
        "art": "oversight",
        "section": "stories",
        "title": "New Jersey Fined Vineland's Data Center $1.07 Million. The Order Gives It 45 Days, Not a Shutdown.",
        "seo_title": "Vineland DataOne fine: what NJDEP's order requires",
        "date": _dt.date(2026, 9, 29),
        "author": "GridWatch AI",
        "tags": ["New Jersey", "Vineland", "DataOne", "Nebius", "NJDEP",
                 "air permits", "gas generators", "enforcement"],
        "summary": (
            "NJDEP's order against DataOne is five pages long, and it says more "
            "than the headlines about it. The $1,072,000 penalty covers 62 gas "
            "engines installed and run without permits. The company has 45 days to "
            "file permit applications, and the engines only have to stop if it "
            "misses that filing deadline. Here is what the order requires, and what"
            " it leaves open."
        ),
        "body": """\
On September 22 the New Jersey Department of Environmental Protection
[fined DataOne $1.07 million](https://dep.nj.gov/newsrel/26_0044/) for
installing and running 62 natural-gas generators at its Vineland data center
without air permits. DEP Commissioner Ed Potosnak called it "by far the
largest" enforcement action ever taken against a data center in New Jersey.
More than twenty outlets carried the story within a day. Most of them ran the
number and a line about "45 days or shut down."

DEP also published the order itself, a five-page
[Administrative Order and Notice of Civil Administrative Penalty Assessment](https://dep.nj.gov/wp-content/uploads/newsrel/2026/dataone75894-aonocapa.pdf).
The order says more than most of the coverage of it. Here is what it says.

## What the state found

The order is issued under New Jersey's Air Pollution Control Act. It rests
on a single inspection, on
[July 29, 2026](https://dep.nj.gov/wp-content/uploads/newsrel/2026/dataone75894-aonocapa.pdf).
Inspectors found sixty-two Caterpillar G3516H engines, each rated at 1,982
kilowatts and burning natural gas. That adds up to roughly
[123 megawatts](https://www.enr.com/articles/63694-nj-fines-data-center-1m-over-123-mw-of-unpermitted-generation)
of unpermitted on-site generation. The order cites two violations:

- **Installing** the engines without a preconstruction permit (N.J.A.C.
  7:27-8.3(a)).
- **Operating** them without an operating certificate (N.J.A.C. 7:27-8.3(b)).

In New Jersey those approvals apply to
[any generator of 37 kilowatts or more](https://dep.nj.gov/newsrel/26_0044/).
Each of these engines is more than fifty times that size. DEP says the
generators
[were not there](https://dep.nj.gov/newsrel/26_0044/) at its previous
inspection, in December 2025. So all 62 were installed and started up in the
roughly seven months between two state visits.

The state was not the first to see them running. In August, the nonprofit
newsroom Floodlight
[flew a thermal drone over the campus](https://floodlightnews.org/new-jersey-data-center-federal-violation/)
and counted at least 45 of the 62 generators running at once. Imagery from a
data company appeared to show 25 running in late June. Floodlight also
reported that DataOne had filed an air permit application for more than 30
gas engines of a different make, and withdrew it in May after DEP found
multiple deficiencies. On August 28, a DEP spokesperson told
[WHYY](https://whyy.org/articles/vineland-new-jersey-data-center-gas-generators-permit/)
that DataOne had no permit for power generators and had not applied for one.

## What the order requires, and when

Paragraph 4 sets the deadlines. DataOne must submit
permit and certificate applications
[within 45 days of receiving the order](https://dep.nj.gov/wp-content/uploads/newsrel/2026/dataone75894-aonocapa.pdf),
and it must answer any DEP request for more information within 14 days. The
order then says that if the applications are **not submitted** within 45
days, the company "must cease installation/operation" of the engines.

That trigger is narrower than "get a permit or shut down." Under the
order's own wording, the shutdown turns on whether DataOne *files* on time.
The order does not say the engines must stop while DEP reviews an
application that was filed on time. That is why Floodlight ran its
follow-up under the headline
[DEP is "letting them run for 45 more days"](https://floodlightnews.org/new-jersey-dataones-illegal-still-running/).

The clock starts when DataOne receives the order, and that date is not
public. The order was signed digitally on the morning of September 22. If
DataOne received it the same day, the 45 days end on November 6.

## The penalty, and how DataOne can contest it

The assessed penalty is
[$1,072,000](https://dep.nj.gov/wp-content/uploads/newsrel/2026/dataone75894-aonocapa.pdf).
The order says DEP's reasoning for that figure is "set forth in the
attachment." That attachment is not part of the five-page PDF DEP
published. The order also reserves DEP's right to add, on top of the
penalty, the economic benefit the company gained by not complying. It does
not put a figure on that.

DataOne has 20 calendar days from receipt to request a hearing. If it does
not ask, the order becomes final on day 21 and the penalty is due. If it
does ask, payment waits until the hearing is resolved. However, the order
states that requesting a hearing
[does not pause its terms](https://dep.nj.gov/wp-content/uploads/newsrel/2026/dataone75894-aonocapa.pdf),
so the 45-day filing requirement runs either way.

The rest of the order recites the law. The
order covers only the violations it lists, and DEP says it keeps the right
to take further action. The Air Pollution Control Act separately sets
penalties of up to $10,000 for a first offense, $25,000 for a second and
$50,000 for each one after that, and
[each day a violation continues counts as a separate offense](https://dep.nj.gov/wp-content/uploads/newsrel/2026/dataone75894-aonocapa.pdf).
None of those per-day amounts has been assessed. They are what the statute
allows, not what DEP has charged.

## What DataOne says

A DataOne spokesperson, Naomi Race, said the company is moving to fuel cells
for the site's permanent power and "will apply for the air permits for the
temporary generators." She also said DataOne
[disagrees with "the temporary generator determination"](https://www.enr.com/articles/63694-nj-fines-data-center-1m-over-123-mw-of-unpermitted-generation).
She did not explain the disagreement, and the order itself does not use the
word "temporary." It treats the 62 engines as significant sources that need
permits. Reporting has not settled whether the company's objection is
about the permits, the penalty, or both. The hearing-request deadline will
show whether DataOne formally contests the order.

The fuel cells are a separate approval. On August 17 the Vineland Planning
Board voted 8-1 for
[300 MW of Bloom Energy fuel cells and a 1.5-million-gallon LNG storage tank](https://whyy.org/articles/vineland-planning-board-approves-data-center-plan/)
on the site. WHYY reported that state permits were still required. Earlier
that month the city had issued
[two stop-work orders](https://whyy.org/articles/vineland-data-center-stop-work-orders/),
on August 6 and August 10, over work on that same equipment that had
started without approvals. According to Floodlight, DataOne gave
[no timeline](https://floodlightnews.org/new-jersey-dataones-illegal-still-running/)
for when the fuel cells would replace the engines.

## Is $1.07 million a lot?

It depends on what you compare it to, and people have compared it to
different things.

DEP compares it to other data center cases in New Jersey, and by DEP's
account it is the largest the state has issued. Critics compare it to the
project's size. Nebius, the company that runs the site's computing, signed a
five-year deal to supply Microsoft with GPU capacity from Vineland worth
[$17.4 billion](https://www.rcrwireless.com/20250910/ai-infrastructure/nebius-microsoft-ai).
Matt Williams of the local group Sustain SJ told Floodlight that
["$1M does not affect companies like DataOne"](https://floodlightnews.org/new-jersey-dataones-illegal-still-running/)
and that the engines should stop immediately. Bruce Buckheit, a former head
of air enforcement at the U.S. EPA, told Floodlight in August that running
the engines unpermitted
[violates federal law](https://floodlightnews.org/new-jersey-data-center-federal-violation/).
After the order came out, he said he suspected the company was "breathing a
sigh of relief" at being allowed to keep them running.

Those are opinions, and they are attributed to the people who hold them. The
order is a fact: a large fine, a filing deadline, and no requirement to
stop the engines while that deadline runs.

## What is not yet public

Several pieces of the record are still missing. The date DataOne received the
order, which starts both the 20-day hearing window and the 45-day filing
window, has not been published, and neither has whether the company requested
a hearing. The order names DEP's Bureau of Air Compliance & Enforcement –
Southern, in Camden, as the office handling the case, under enforcement ID
**PEA260001-75894**. The attachment explaining how DEP arrived at $1,072,000,
and whether any economic-benefit amount was calculated, is not part of the
published PDF. Once DataOne files, the applications go to DEP's Bureau of
Stationary Sources. DEP has not said whether the permit for 123 MW of gas
engines will have a public notice and comment period.

The order of events here is also notable. The engines were running before
any agency with authority over air emissions had approved them. A local site
plan approval does not cover that. The separate state air permit is where a
facility's allowed emissions are set.

---

**See also:** [Vineland community briefing](/communities/vineland-nj.html) ·
[DataOne / Nebius project dossier](/projects.html#p-microsoft-nebius-new-jersey) ·
[Millville, which banned data centers next door](/communities/millville-nj.html) ·
[New Jersey state page](/states/new-jersey.html) ·
[Where to find a project's permit record](/projects.html#records)
""",
    },
    {
        "id": "california-newsom-signs-seven-data-center-bills-2026",
        "art": "bills",
        "section": "stories",
        "title": "Newsom Signed Seven Data Center Bills. None of Them Has a Threshold Yet.",
        "seo_title": "California data center bills signed: what seven new laws require",
        "date": _dt.date(2026, 9, 26),
        "author": "GridWatch AI",
        "tags": ["California", "Newsom", "legislation", "ratepayer protection",
                 "water", "CPUC", "CEQA", "disclosure", "cost-shifting"],
        "summary": (
            "On September 21, Governor Newsom signed seven data center bills into "
            "law -- the same package he blocked a year ago. The laws shift grid "
            "upgrade costs to operators, mandate water and energy disclosure, and "
            "strip a blanket environmental exemption. But every dollar figure and "
            "megawatt trigger is delegated to future CPUC rulemaking, with no "
            "filing deadline. Here is what each bill actually requires, and what it"
            " leaves to regulators."
        ),
        "body": """\
On September 21, 2026, Governor Gavin Newsom signed seven bills regulating
data centers in California. His office called them "the most comprehensive
data center laws in the nation"
([Governor's press release, Sep 21](https://www.gov.ca.gov/2026/09/21/governor-newsom-signs-most-comprehensive-data-center-laws-in-the-nation-providing-communities-more-control-on-water-electricity-and-land-use/)).

A year earlier, he vetoed the water disclosure bill that started this
legislative push. Assemblymember Diane Papan's AB 93 would have required
data center operators to report water use under penalty of perjury. Newsom's
veto message said he was "reluctant to impose rigid reporting requirements
about operational details on this sector without understanding the full
impact on businesses"
([CalMatters, Aug 2026](https://calmatters.org/environment/2026/08/california-data-centers-water-transparency-bills/)).

What changed is not hard to find. Monterey Park became the first U.S. city
to permanently ban data centers by popular vote, 86% yes, in June 2026.
Twenty-two other California communities followed with their own moratoriums
or bans. A May 2026 Gallup poll found 70% of Americans oppose data center
construction in their communities
([CalMatters, Sep 2026](https://calmatters.org/economy/technology/2026/09/new-california-laws-data-centers/)).

Newsom said: "We don't have to sell out Californians or sacrifice our
well-being to innovate and succeed"
([Governor's press release, Sep 21](https://www.gov.ca.gov/2026/09/21/governor-newsom-signs-most-comprehensive-data-center-laws-in-the-nation-providing-communities-more-control-on-water-electricity-and-land-use/)).

Here is what the seven bills actually do — and, just as important, what
they leave undone.

---

## The three electricity bills

These are the core of the package. Together they are supposed to prevent
grid upgrade costs from being shifted onto residential ratepayers.

**SB 886** (Senators Steve Padilla and Jerry McNerney) — the *California
Technology Innovation and Ratepayer Protection Act*. Data centers connecting
at the transmission level must bear the costs of all transmission facility
upgrades and usage. If a facility departs the system or fails to reach its
projected demand, it owes a 10-year early termination fee calculated as
the revenue gap between projected and actual consumption. The CPUC must
adopt conforming tariffs by January 1, 2028; the rules apply to agreements
signed on or after January 1, 2027
([National Law Review, Sep 2026](https://natlawreview.com/article/california-signs-sweeping-data-center-energy-laws)).

**AB 2383** (Assemblymember Rick Chavez Zbur) — data centers must comply
with state clean energy procurement requirements and pay incremental
generation cost increases for a minimum 10-year period. Electric service
providers and community choice aggregators must adopt conforming tariffs
by January 1, 2027
([National Law Review, Sep 2026](https://natlawreview.com/article/california-signs-sweeping-data-center-energy-laws)).

**SB 1168** (Senator Jerry McNerney) — directs the California Energy
Commission to assess rate structure opportunities that prevent
cost-shifting to other ratepayers
([National Law Review, Sep 2026](https://natlawreview.com/article/california-signs-sweeping-data-center-energy-laws)).

## The three water and disclosure bills

**AB 1577** (Assemblymember Rebecca Bauer-Kahan) — energy reporting to the
California Energy Commission, including data center location and size,
power usage effectiveness metrics, and fuel consumption from onsite
generators. Local permit applicants must also disclose expected annual
energy consumption and sound levels. The Energy Commission must assess
electrical load trends beginning with its 2029 integrated energy policy
report
([National Law Review, Sep 2026](https://natlawreview.com/article/california-signs-sweeping-data-center-energy-laws)).

**AB 2469** (Assemblymember Diane Papan) — bars local governments from
approving new or expanded data centers unless developers disclose water
plans and cover full water infrastructure costs
([CalMatters, Aug 2026](https://calmatters.org/environment/2026/08/california-data-centers-water-transparency-bills/)).

**AB 2619** (Assemblymember Diane Papan) — requires data center operators
to disclose estimated or actual water sources and usage when seeking or
renewing business licenses or permits. This is the direct successor to
the AB 93 that Newsom vetoed in 2025. It passed the Senate 30-9
([CalMatters, Aug 2026](https://calmatters.org/environment/2026/08/california-data-centers-water-transparency-bills/)).

## The environmental review bill

**SB 887** (Senator Steve Padilla) — removes blanket CEQA (California
Environmental Quality Act) exemptions for data centers. Projects that
meet state water and energy conservation standards can qualify for
expedited approval, but they can no longer skip environmental review
entirely
([Governor's press release, Sep 21](https://www.gov.ca.gov/2026/09/21/governor-newsom-signs-most-comprehensive-data-center-laws-in-the-nation-providing-communities-more-control-on-water-electricity-and-land-use/)).

---

## What is not in any of them

No bill in the package caps data center load, blocks a project, or sets a
megawatt threshold above which the new duties attach. No bill states a
dollar threshold or a megawatt trigger. No bill sets a filing deadline for
the CPUC rulemaking that will determine the actual cost-shifting
mechanism. As mGrid's analysis put it: "The package moves a cost without
naming it"
([mGrid, Sep 21](https://mgrid.org/2026/09/21/newsom-signs-seven-data-center-laws-that-shift-grid-upgrade-costs-with-none-of-the-thresholds-written-yet/)).

The one hard date is SB 886's tariff deadline: the CPUC must adopt new
tariffs by January 1, 2028, and the rules apply to agreements signed on or
after January 1, 2027. Everything else — what counts as a data center for
reporting purposes, what constitutes an "incremental generation cost,"
how water disclosure is enforced — is delegated to future proceedings.

California data centers currently draw approximately 1,000 MW, projected to
reach 4,500 MW (about 9% of peak demand) by 2040
([National Law Review, Sep 2026](https://natlawreview.com/article/california-signs-sweeping-data-center-energy-laws)).
The rules that will govern how that load pays its way do not exist yet.

Assemblymember Papan acknowledged the gap: "When you're looking down the
barrel of public outcry that says we don't want them at all ... then you
know the atmosphere has changed"
([CalMatters, Sep 2026](https://calmatters.org/economy/technology/2026/09/new-california-laws-data-centers/)).

## What changed for pending proposals

For California data center proposals now before local planning bodies, three
things changed on September 21:

1. **The blanket CEQA exemption is gone.** Under SB 887, a developer can no
   longer skip environmental review.

2. **Water disclosure is now a condition of approval.** AB 2469 bars local
   governments from approving a new or expanded facility unless the developer
   discloses its water plan and covers infrastructure costs.

3. **The cost-shifting principle is in statute.** SB 886 and AB 2383
   establish that data centers pay their own transmission and generation
   costs. The tariffs are not written yet, but the legislative intent is on
   the record.

The Data Center Coalition, whose members include Google, Microsoft, and
OpenAI, warned that "further regulation could push the data center industry
out of California"
([CalMatters, Sep 2026](https://calmatters.org/economy/technology/2026/09/new-california-laws-data-centers/)).
Arnab Pal of Deploy Action responded: "I don't think these bills are the
end of this fight"
([CalMatters, Sep 2026](https://calmatters.org/economy/technology/2026/09/new-california-laws-data-centers/)).

The laws are a framework, not a finished product. The CPUC rulemaking will
determine how the cost provisions work in practice. The proceeding to watch
is CPUC Proceeding A.24-11-007.

---

**See also:**
[California's 23 moratoriums and bans](/states/california) |
[The bills on Newsom's desk (Sep 11 post)](/blog/california-moratorium-wave-2026) |
[Moratorium tracker](/moratoriums)
""",
    },
    {
        "id": "trump-ai-force-gop-split-2026",
        "art": "oversight",
        "section": "stories",
        "title": "Trump Announced an AI Force. The Same Week, His Own Pollster Said Data Centers Are a Losing Issue.",
        "seo_title": "Trump AI Force vs GOP data center backlash September 2026",
        "date": _dt.date(2026, 9, 25),
        "author": "GridWatch AI",
        "tags": ["federal policy", "Trump", "AI Force", "polling", "midterms",
                 "Texas", "Abbott", "California", "Newsom", "Republican",
                 "moratorium", "ratepayer protection"],
        "summary": (
            "On September 19, President Trump announced an 'AI Force' modeled on "
            "the Space Force and promised an AI czar. Four days earlier, his own "
            "pollster told Republican candidates that unqualified support for data "
            "centers is 'a losing position.' The same weekend, Texas froze all data"
            " center environmental permits and California signed seven data center "
            "laws. What actually happened, and what it means for local decisions."
        ),
        "body": """\
On September 19, 2026, President Trump posted on Truth Social that he was
"forming the AI Force, much like I did Space Force" and would soon appoint
an AI czar to oversee the industry. He called data centers "prestigious"
and said communities that host them get "Higher Salaries, Lower Taxes, and
Safer Streets." He added: "We will not in any way hinder or stifle the
Growth of this incredible Industry. Rather, we will cherish it, help it,
and watch over it, as it grows!"
([NBC News, Sep 19](https://www.nbcnews.com/politics/white-house/artificial-intelligence-task-force-czar-technology-trump-rcna598688);
[Al Jazeera, Sep 19](https://www.aljazeera.com/news/2026/9/19/trump-says-he-will-create-ai-force-with-new-ai-czar);
[Fortune, Sep 19](https://fortune.com/2026/09/19/trump-ai-force-czar-law-enforcement-role-slowdown-development/)).

The announcement was short on structure. Trump did not name the czar, did not
say where the AI Force would sit in the federal government, and did not explain
how it would differ from the existing AI initiatives his administration has
already stood up. The previous AI and crypto czar, venture capitalist David
Sacks, stepped down earlier in 2026 due to term limits for special government
employees and moved to an advisory role
([NBC News, Sep 19](https://www.nbcnews.com/politics/white-house/artificial-intelligence-task-force-czar-technology-trump-rcna598688)).

What makes the announcement worth watching is not the announcement itself. It
is the four days around it.

---

## His own pollster said the opposite

Four days before Trump posted, his longtime pollster Tony Fabrizio sent a
two-page memo to Republican candidates. Axios obtained the document on
September 15. Its core finding: **"Unqualified support for building more AI
data centers is a losing position"**
([Axios, Sep 15](https://www.axios.com/2026/09/15/trump-pollster-data-center-republicans-midterm-election);
[IBTimes, Sep 16](https://www.ibtimes.com/trumps-pollster-warns-gop-against-unqualified-support-ai-data-centers-opposition-remains-high-3807513)).

The numbers in the memo:

- **65%** of registered voters oppose building more data centers without
  conditions, versus 24% who support it.
- **61%** would allow construction *if* developers met requirements — paying
  their own infrastructure costs, protecting consumers from higher utility
  bills, and safeguarding local water and natural resources.
- **28%** favor stopping construction entirely.

Fabrizio's advice to candidates was a three-step script: (1) validate the
concern — acknowledge that voters worry about utility bills and grid strain;
(2) draw the line — refuse projects that force families to subsidize them;
(3) then build — support projects where companies pay for infrastructure and
accept "legally enforceable accountability." He wrote: "This converts the
candidate from a defender of technology companies into the person imposing
rules on them"
([IBTimes, Sep 16](https://www.ibtimes.com/trumps-pollster-warns-gop-against-unqualified-support-ai-data-centers-opposition-remains-high-3807513)).

His specific warning: do not say "I support building more data centers."

## Republicans are already breaking ranks

The memo landed in a party that was already fracturing on the issue.

**Amy Kremer**, a Georgia RNC committeewoman and chair of the group Humans
First, launched the "AI Data Center Revolt" bus tour at the Republican
National Convention in Dallas, with stops planned in Texas, Ohio, Iowa,
Georgia, and North Carolina — states where Republicans need turnout in
November. Kremer told Semafor: "Unlike the data center cheerleaders, I was one
of the earliest and most outspoken supporters of President Trump." She added
that "decisions about the construction of data centers are local ones not
made by the White House or Congress"
([Semafor, Sep 9](https://www.semafor.com/article/09/09/2026/sitting-rnc-member-challenges-trump-on-data-centers)).

Newsweek tallied at least eight Republican officeholders who have publicly
broken with Trump on data centers
([Newsweek, Sep 2026](https://www.newsweek.com/list-of-republicans-publicly-breaking-with-trump-on-ai-data-centers-12391133)):

- **Mike Rogers** (Michigan Senate nominee) called for a one-year statewide
  moratorium and a "fair, transparent approval process that puts local
  communities first."
- **Sen. Jon Husted** (Ohio) introduced the Ratepayer Protection Act to
  prevent utility customers from shouldering data center costs.
- **Rep. Tom Barrett** (Michigan) introduced two bills protecting local control
  over data center projects.
- **Gov. Greg Abbott** (Texas) paused projects and said developers "dug their
  own grave" by failing to engage communities.
- **Stacy Garrity** (Pennsylvania gubernatorial nominee) called for a pause on
  development.
- **Rep. Tom Tiffany** (Wisconsin gubernatorial nominee) pledged to end tax
  breaks for data centers.
- **Rep. Nancy Mace** (South Carolina) called for a one-year moratorium and
  opposed eminent domain use for data centers.
- **Rep. Tim Burchett** (Tennessee) suggested data centers be located on
  military installations instead of residential areas.

## Two days later, two governors acted

On September 21 — two days after the AI Force announcement — two of the
largest states in the country moved in the opposite direction from the
White House.

**Texas.** Governor Abbott directed the Texas Commission on Environmental
Quality (TCEQ) to halt all environmental permits for data center projects
until ERCOT and the Texas Water Development Board complete power and water
audits. TCEQ must report back by October 19; the ERCOT audit could run
through December. Abbott laid out five conditions: projects must cover all
electrical infrastructure costs, result in lower residential bills, not
compromise grid reliability, not use water needed by local communities, and
abide by setback requirements. He also said he would work with the
legislature to eliminate financial incentives for data centers. Only 28% of
data centers responded to a state-mandated water usage survey
([Texas Tribune, Sep 21](https://www.texastribune.org/2026/09/21/texas-data-center-moratorium-water-energy/);
[Governor Abbott press release, Sep 21](https://gov.texas.gov/news/post/governor-abbott-directs-tceq-to-halt-data-center-permits);
[CNBC, Sep 21](https://www.cnbc.com/2026/09/21/texas-governor-abbott-ai-data-center-permits.html)).

This was Abbott's second escalation. In August he had imposed a moratorium on
new data center grid connections. The TCEQ permit freeze extends the halt to
air and water permits — the environmental approvals a project needs before it
can break ground.

**California.** Governor Newsom signed seven bills on the same day. The
package includes SB 886 (the California Technology Innovation and Ratepayer
Protection Act, requiring the CPUC to assign transmission upgrade costs to
data centers), AB 2383 (requiring data centers to comply with state clean
energy procurement and pay incremental generation costs for at least 10
years), AB 1577 (energy reporting to the California Energy Commission),
AB 2469 and AB 2619 (water use disclosure), SB 887 (removing blanket
environmental exemptions for data centers), and SB 1168 (data center rate
structures). Newsom said: "With these laws, we are ensuring that Californians
remain in the driver's seat — and that those profiting from data centers
aren't doing so at our expense"
([Governor Newsom press release, Sep 21](https://www.gov.ca.gov/2026/09/21/governor-newsom-signs-most-comprehensive-data-center-laws-in-the-nation-providing-communities-more-control-on-water-electricity-and-land-use/);
[CalMatters, Sep 2026](https://calmatters.org/economy/technology/2026/09/new-california-laws-data-centers/)).

Newsom had vetoed a similar water disclosure bill in 2025. A May 2026 Gallup
poll found 70% of Americans oppose data center construction in their
communities
([CalMatters, Sep 2026](https://calmatters.org/economy/technology/2026/09/new-california-laws-data-centers/)).

## What the announcement does and does not change

The AI Force announcement does not change federal law. It does not override
local zoning codes. It does not preempt state environmental permits. What it
does is signal that the White House will continue to push for faster federal
permitting on public lands — the July 2025 Executive
Order 14318 on data center permitting is the operative policy, and that
order applies to projects over 100 MW on federal land
([Federal Register](https://www.whitehouse.gov/presidential-actions/2025/07/accelerating-federal-permitting-of-data-center-infrastructure/)).

What *has* changed this week is the political landscape. The president's own
pollster is telling Republican candidates not to say "I support building more
data centers." An RNC committeewoman is running a bus tour against them. The
two largest states, one red and one blue, froze permits and signed laws on
the same day. Abbott, Newsom, Fabrizio and the Republicans on the Newsweek
list are converging on a similar set of conditions:

1. **Developers pay their own infrastructure costs,** with no ratepayer
   subsidies for grid upgrades or transmission builds.
2. **Water and power use is disclosed** as a condition of the permit rather
   than voluntarily.
3. **Accountability is enforceable,** written into a zoning approval or a
   utility contract rather than a press release.

---

**See also:**
[Trump's federal data center program](/blog/trump-data-center-support-2026) |
[Moratorium tracker](/moratoriums) |
[Texas state page](/states/texas) |
[California state page](/states/california)
""",
    },
    {
        "id": "georgia-data-center-lawsuits-statesboro-effingham-2026",
        "art": "oversight",
        "section": "stories",
        "title": "Two Georgia Data Center Lawsuits in Five Days, and Neither One Argues the Project Is a Bad Idea",
        "seo_title": "Statesboro and Effingham data center lawsuits explained",
        "date": _dt.date(2026, 9, 25),
        "author": "GridWatch AI",
        "tags": ["Georgia", "Statesboro", "Bulloch County", "Effingham County",
                 "OpenAI", "Project Camellia", "lawsuits", "rezoning",
                 "Open Meetings Act", "Zoning Procedures Law"],
        "summary": (
            "Residents in Statesboro and Effingham County, Georgia filed "
            "separate Superior Court challenges to data center decisions "
            "between September 17 and 21. One attacks a rezoning, the other "
            "attacks how a development authority kept OpenAI's deal quiet. "
            "Both lean on process rather than on whether a data center "
            "belongs there, and both started on a clock."
        ),
        "body": """Between September 17 and September 21, residents in two
Georgia communities went to Superior Court over data centers.
In Statesboro they are challenging the rezoning of a 27-acre tract on
Burkhalter Road. In Effingham County, a conservation group and five residents
are challenging how the county's Industrial Development Authority negotiated
and signed the deal for OpenAI's Project Camellia.

Neither complaint asks a judge to decide whether a data center is a good
idea. Both argue that the local government skipped steps it was required to
take, and the grounds these suits rest on are matters of public record that
existed before the votes, not only after them.

## Statesboro: a rezoning appeal filed on a 30-day clock

On August 18, Statesboro City Council voted 3-2 to rezone about 27 acres at
6539 Burkhalter Road from R-4 high-density residential to O, office and
business, [according to the Statesboro Herald](https://www.statesboroherald.com/local/statesboro-mayor-and-council-approve-rezoning-for-burkhalter-data-center-by-3-2-vote/).
[Grice Connect reported](https://www.griceconnect.com/local-government/mayor-breaks-tie-as-statesboro-council-approves-burkhalter-road-rezoning-12680718)
that the mayor broke a tie to pass it. The applicant, 4AM Development LLC,
had submitted a sketch of a two-story data center of roughly 230,000 square
feet.

On September 17, eleven residents and the nonprofit Coastal Communities
United filed what the [Herald describes](https://www.statesboroherald.com/local/eleven-citizens-and-nonprofit-group-file-legal-challenge-to-statesboro-data-center-rezoning/)
as a "petition for review/appeal and request for declaratory judgment" in
Bulloch County Superior Court, naming the city and 4AM Development. The
Herald says it was filed to meet a 30-day deadline. The window to appeal a
zoning decision is short, and residents who wait to see whether a project
actually moves forward can lose the right to challenge it.

According to the Herald and [WTOC](https://www.wtoc.com/2026/09/22/group-sues-statesboro-over-data-center-rezoning/),
the petition argues that:

- **The city did not follow its own rules.** The petitioners say the city
  disregarded its own procedural requirements. WTOC reports the petition lists
  what the city did not require before voting: traffic studies, an
  environmental impact assessment, consultation with the Georgia Department of
  Natural Resources, and a hazardous-materials review covering battery
  storage, diesel generators and cooling systems.
- **The project breaks the city's own data center ordinance.** Council
  adopted a Data Centers Ordinance on June 2, [by a 3-1 vote](https://www.thegeorgiavirtue.com/bulloch-local-government/statesboro-council-approves-data-center-ordinance-in-3-1-vote/).
  The petitioners say that ordinance prohibits hyperscale facilities. The
  developers have applied to Georgia Power for up to 99 megawatts, [the Herald
  reports](https://www.statesboroherald.com/local/burkhalter-road-data-center-developers-intend-to-move-forward-despite-challenge-to-zoning/),
  which the petition says is only one megawatt under that threshold and is
  hyperscale in substance. That is the petitioners' reading of the ordinance.
  A court has not ruled on it.
- **It is spot zoning, and it takes neighbors' property value.** The petition
  also claims spot zoning, due process and equal protection violations, and
  "inverse condemnation," a theory that government action reduced the value of
  neighboring property enough to count as a taking. It cites harm to the
  watershed and aquifer, noise, vibration, traffic and property values.

The petitioners ask the court to declare the rezoning void, to declare the
data center ordinance unconstitutional, and to send the matter back to
council with instructions to follow its own code. Robert Abney Fricks Sr., a
Warner Robins attorney, represents them.

**Whether the suit pauses anything is disputed.** WTOC reports that filing
under Georgia's Zoning Procedures Law stays proceedings. But City Attorney
Cain Smith told the Herald the lawsuit would not, on its own, stay the
project's special use permit process unless a court grants injunctive
relief.

The city confirmed it was served on September 21. In a statement quoted by
WTOC, the city said it "intends to meet" the 30-day response deadline and
would not comment further while the matter is pending. WTOC gives the case
number as SUCV2026000219. The developers told the Herald they intend to go
ahead. Charles Way, one of them, said they have more than one potential end
user and are close to an agreement with one.

Separately, Bulloch County, which surrounds Statesboro, has a moratorium on
data center permitting in its unincorporated areas that runs through
December 31, 2026. Commissioners [extended it 5-0 in May](https://www.thegeorgiavirtue.com/bulloch-local-government/bulloch-commissioners-voice-opposition-to-data-centers-vote-to-extend-moratorium/).
The Burkhalter Road site is inside the city limits, so that moratorium does
not cover it.

## Effingham County: the second Project Camellia suit

OpenAI's Project Camellia was announced on July 22 [as a $20 billion
campus](https://thecurrentga.org/2026/07/22/20-billion-openai-data-center-to-open-in-effingham-county/)
at the Savannah Gateway Industrial Hub near Rincon. On September 2, three
residents filed the first lawsuit over it. That suit challenges the county's
August 4 ordinance allowing data centers in industrial zoning districts, and
argues the county skipped required hearings. We covered it
[in our September 6 roundup](/blog/week-in-review-2026-09-06).

The second suit, filed September 21 in Effingham County Superior Court, has a
different target. The plaintiffs are the conservation group One Hundred
Miles and residents Amy Collins, Robert Collins, Elizabeth Fisher, Crystal
Hayes and Manjusha Sheobaran, represented by the Southern Environmental Law
Center. They name the Effingham County Industrial Development Authority and
Octans GA, an OpenAI affiliate, [according to WTOC](https://www.wtoc.com/2026/09/21/georgia-group-sues-over-openai-data-center-deal-effingham-county/).

As reported by [WTOC](https://www.wtoc.com/2026/09/21/georgia-group-sues-over-openai-data-center-deal-effingham-county/),
the [Effingham Herald](https://www.effinghamherald.net/data-centers/second-lawsuit-targets-effingham-ida-over-openai-data-center-one-hundred-miles-southern-environmental-law-center-project-camellia-georgia/),
[The Current](https://thecurrentga.org/2026/09/21/new-lawsuit-alleges-unfair-secrecy-around-effingham-data-center/)
and [The Georgia Virtue](https://www.thegeorgiavirtue.com/local-government-south-georgia/second-project-camellia-lawsuit-takes-aim-at-secrecy-by-effingham-county-industrial-development-authority/),
the complaint alleges that the authority:

- entered a nondisclosure agreement over the project in October 2025 and
  negotiated behind it into 2026;
- moved its regular July meeting without the week's public notice Georgia law
  requires;
- listed the item on its July agenda as "Project Gateway," without saying it
  was a data center or that it involved tax incentives;
- discussed the tax deal in closed executive sessions;
- sold publicly owned land to Octans without the public vote that property
  sales require; and
- did not release records residents asked for.

The Georgia Virtue counts four alleged Open Meetings Act violations and one
Open Records Act violation. The plaintiffs ask the court to declare the tax
agreement and the land sale void, and to order release of the May and July
purchase and sale agreements.

The stakes are large. The authority's memorandum of understanding with Octans
[grants a 50% property tax abatement for 15 years](https://www.wtoc.com/2026/07/30/records-show-effingham-county-leaders-finalized-massive-tax-break-20b-openai-data-center-day-before-public-announcement/),
and WTOC reported it was signed the day before the public announcement. WTOC
and the Effingham Herald now put the value of the abatements at nearly $900
million. Neither outlet says how that figure was calculated. The Herald
describes the project as needing up to 3.2 gigawatts of power.

The authority told the Herald it "will respond appropriately through the
legal process." It told The Current it would review the allegations once it
receives formal notice. No court has ruled in either Effingham case.

## Where the cases stand

Both cases are at the very start. The defendants have not yet answered in
court.

**See also:** [Burkhalter Road project dossier](/projects.html#p-burkhalter-road-statesboro-ga) ·
[Project Camellia dossier](/projects.html#p-openai-project-camellia-effingham-ga) ·
[Statesboro community briefing](/communities/statesboro-ga.html) ·
[Effingham County community briefing](/communities/effingham-county-ga.html) ·
[Georgia state briefing](/states/georgia.html) ·
[Where to find a project's permit record](/projects.html#records)
""",
    },
    {
        "id": "climate-week-amazon-pecos-brewster-2026",
        "art": "grid",
        "section": "stories",
        "title": "Climate Week Put Amazon's Texas Gas Plant on the Agenda. Its Developer Is Already Pitching the Next County.",
        "seo_title": "Amazon's Pecos gas plant, Climate Week and Brewster County",
        "date": _dt.date(2026, 9, 22),
        "author": "GridWatch AI",
        "tags": ["Amazon", "Texas", "Pecos County", "Brewster County",
                 "Pacifico Energy", "natural gas", "Climate Week",
                 "renewable energy claims", "private equity", "off-grid power"],
        "summary": (
            "During Climate Week NYC, Amazon workers and Bill McKibben pointed at "
            "the 35-turbine gas plant Amazon is financing in Pecos County, Texas. "
            "The same week, that plant's developer met Brewster County officials "
            "about a second off-grid data center and gas plant in the Glass "
            "Mountains. What the claims on both sides do and do not show."
        ),
        "body": """\
Climate Week NYC opened on September 20, and data centers are the theme it
cannot get away from. On September 22, *Democracy Now!* broadcast from outside
Amazon's New York office with Bill McKibben (350.org, Third Act) and Kavita
Sthanumurthy, a former Amazon software engineer with Amazon Employees for
Climate Justice. [Their target](https://www.democracynow.org/2026/9/22/un_climate_week)
was the gas plant Amazon is financing in Pecos County, Texas, to run its new
data center campus north of Fort Stockton: 35 turbines, set against Amazon's
public claim to run on renewable energy.

That is the national story. The local one is next door. Four days
earlier, [Marfa Public Radio reported](https://www.marfapublicradio.org/news/2026-09-18/developer-behind-amazons-pecos-county-data-center-approaches-brewster-county-officials)
that Pacifico Energy, the company developing the Pecos County plant, had met
Brewster County officials about a similar project: an off-grid data center and
natural-gas power plant on a roughly 8,400-acre ranch in the Glass Mountains.

## What is already built in Pecos County

We covered the Pecos County plant [in August](/blog/amazon-pecos-county-gas-plant-2026.html),
and the [project dossier](/projects.html#p-amazon-fort-stockton-pecos) keeps
its timeline. In brief:

- Pacifico [announced GW Ranch](https://finance.yahoo.com/news/pacifico-energy-announces-gw-ranch-130000590.html)
  in August 2025 as an off-grid campus on more than 8,000 acres, gas turbines
  plus batteries, built for hyperscale data centers.
- In January 2026 Pacifico said it had secured a [TCEQ air permit for 7.65 GW](https://finance.yahoo.com/news/pacifico-energy-secures-7-65-120000106.html)
  of gas-fired generation, which it described as the largest air permit
  granted in the United States.
- In August, Amazon [confirmed it is financing the plant](https://techxplore.com/news/2026-08-amazon-massive-private-gas-centers.html)
  to power its campus. Permitting records reviewed by the
  [*New York Times*](https://www.nytimes.com/2026/08/08/climate/amazon-data-center-texas-pollution.html)
  allow up to 33 million tons of CO2 a year. That is a permit ceiling, not a
  measured output, and a plant rarely runs at its ceiling. But it is the number
  the state signed off on.

Because the plant does not connect to the ERCOT grid, it largely sidesteps the
reviews that apply to grid-connected projects. When Gov. Abbott [paused new data center
approvals](https://www.texastribune.org/2026/08/03/texas-data-center-project-audit-greg-abbott/)
pending an ERCOT and PUCT audit in August, off-grid projects like this one
were noted as largely unaffected. There is no utility rate case, so there is no
ratepayer docket.

## What the Climate Week protest actually claimed

The protesters' central number is that Amazon's renewable share is "closer to
22%," not 100%. Here is where each number comes from.

- **Amazon's claim** is precise about its wording. Its [2025 sustainability report](https://www.aboutamazon.com/news/sustainability/amazon-sustainability-report-2025)
  says it *matched* 100% of the electricity its global operations consumed
  with renewable energy, for the third year in a row. "Matched" means Amazon
  bought or contracted for as much renewable power, including renewable energy
  credits, as it used over the year. It does not mean the electrons at any
  given data center were renewable at any given hour.
- **The 22% figure** comes from a [July 2024 report](https://techxplore.com/news/2024-07-years-amazon-climate-pledge-workers.html)
  by Amazon Employees for Climate Justice. It estimated the share of renewable
  power Amazon's data centers drew from the local utilities that serve them.
  Amazon said the report had "incorrect findings and assumptions." It is the
  group's estimate, it is two years old, and it predates the Pecos plant.
- **What nobody disputes** is that Amazon's emissions are rising. ESG Dive
  [reported](https://www.esgdive.com/news/amazon-2025-emissions-jump-as-ai-brings-momentum-and-complexity-report/825667/)
  that Amazon's absolute carbon emissions rose 16% in 2025, with scope 2
  (purchased electricity) up 34%. Amazon's own framing was that AI is
  "creating new demands for energy, water, and infrastructure."

Both of the first two statements can be true at once. An annual renewable
*match* made through credit purchases elsewhere does nothing to the air
permit, the turbines, or the water drawn at a site in West Texas. A "100%
renewable" claim does not by itself say how the power was matched, where, in
which hours, or whether it covers a power plant on the site.

## What happened in Brewster County

Per [Marfa Public Radio](https://www.marfapublicradio.org/news/2026-09-18/developer-behind-amazons-pecos-county-data-center-approaches-brewster-county-officials),
Pacifico representatives met Brewster County officials with no formal
presentation, describing the project as very early. The concept they described
was an off-grid data center powered by gas turbines, possibly with solar and
batteries. It would employ 100 to 200 people, might include worker housing, and
would cost somewhere between $5 billion and $60 billion. That range is
Pacifico's own, and a twelve-fold spread tells you how early this is.

County Judge Greg Henington told the company, "we're not taking this, like a
lay down," and raised noise, water use, and the county's identity. About ten
residents spoke against it, citing air quality, noise, and the dark skies that
the region's tourism depends on. No development agreement was presented,
though the idea came up several times.

Brewster County officials have something Pecos County did not: a first
project to look at. In Pecos County, the county's main lever was the [Chapter 312 tax abatement](https://www.co.pecos.tx.us/commissioners-court-regular-session-agenda-6222026/)
for the GW Ranch reinvestment zone, heard in June 2026. Texas counties generally
lack zoning power over unincorporated land, so an abatement agreement is where
conditions go.
Floyd County commissioners [said they would use](https://www.rfdtv.com/texas-county-uses-tax-incentives-to-steer-data-center-development)
exactly that tool to put conditions on Amazon's Floydada campus. If Pacifico
seeks an abatement in Brewster County, that agreement is where noise limits,
lighting, water reporting, and decommissioning terms would be set.

## Who is paying for the gas buildout

Pecos County is not the only place a data center is getting its own gas plant,
and the money behind these projects increasingly isn't the tech company. Timed
to Climate Week, the Private Equity Stakeholder Project [published research](https://pestakeholder.org/news/pe-in-ai-nyc-climate-week/)
on private equity's role in data centers and power. It is an advocacy group, so
read its framing as advocacy, but its numbers are cited:

- Citing S&P Global, it puts private equity investment in U.S. data centers at
  **$45.7 billion in 2025, roughly 72%** of all investment in the sector, and
  says PE firms back half of the top 10 U.S. data center companies.
- DigitalBridge, a data-center investor, agreed this summer to acquire ArcLight
  Capital Partners, which owns about 20.8 GW of power generation, including gas.
- EQT-backed EdgeConneX is developing data centers alongside gas generation in
  Ohio, and EQT is moving to acquire the utility AES.

Why this matters locally: the entity across the table from a county is often
not the brand on the building. In Pecos County the plant is Pacifico's and the
campus is Amazon's, filed under Amazon Data Services. Owner, financier and
tenant can be three different companies.

## See also

- [Amazon Fort Stockton campus dossier](/projects.html#p-amazon-fort-stockton-pecos): dated, sourced timeline
- [Our August post on the Pecos County plant](/blog/amazon-pecos-county-gas-plant-2026.html)
- [Texas state briefing](/states/texas.html): moratoriums, officials, and the PUC
""",
    },
    {
        "id": "loudoun-pause-vote-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Loudoun County Did Not Pause Data Centers. It Voted to Draft a Pause.",
        "seo_title": "Loudoun data center pause: what the 7-1-1 vote did",
        "date": _dt.date(2026, 9, 20),
        "author": "GridWatch AI",
        "tags": ["Virginia", "Loudoun County", "moratoriums", "zoning", "data centers", "Amazon"],
        "summary": ("The world's largest data center market voted 7-1-1 on September 15 to "
                   "direct staff to draft a twelve-month pause. It did not enact one, the "
                   "formal vote is in October, and the county attorney's memo says a true "
                   "moratorium is not legal in Virginia at all. Here is what the memo says"
                   " survives legal review, and the application type no pause can touch."),
        "body": """On the night of Tuesday, September 15, the Loudoun County Board of Supervisors
took a 7-1-1 vote on data centers. By Wednesday morning the headlines read
"Loudoun County votes to pause new data center applications," "Loudoun County
board pauses data center applications," and "Data center hot spot Loudoun
County puts pause on new developments for one year."

None of those is quite what happened. The gap between them and the record
matters, because Loudoun is the county every other county cites.

Here is what the board actually did.

## The vote was to draft a pause, not to start one

The motion directed county staff to prepare a resolution for a temporary
pause. It did not enact one. The [Loudoun
Times-Mirror](https://www.loudountimes.com/news/business_and_economy/board-of-supervisors-effectively-pauses-some-data-center-and-substation-applications-ahead-of-formal-vote/article_a7f161d6-26b3-48c4-bcbe-0017150250f2.html)
reported the tally as 7-1-1 on September 15. In favor were Chair Phyllis
Randall (D-At-Large) and Supervisors Juli Briskman (D-Algonkian), Mike Turner
(D-Ashburn), Sylvia Glass (D-Broad Run), Matt Letourneau (R-Dulles), Laura
TeKrony (D-Little River) and Koran Saines (D-Sterling). Supervisor Kristen
Umstattd (D-Leesburg) voted against. Supervisor Caleb Kershner (R-Catoctin)
abstained.

The same report says the formal vote on the resolution is planned for October
20, and that county staff did not recommend taking further action on the
subject. In the meantime, a county spokesperson told the paper the board's
intent is for the pause to be effective immediately — an intent, stated by a
spokesperson, which is a different thing from an adopted resolution.

Randall herself put the label plainly. She said the measure is not a
moratorium, and described it as a way to give the county time to write new
rules for data centers and their effects on nearby communities, according to
[WJLA](https://wjla.com/news/local/loudoun-county-data-centers-development-applications-board-supervisors-pause-northern-virginia-regulations-leesburg-catoctin-grid-reliability-dominion-energy-merger-power-lines-laws).

The outlets also do not agree on when the final vote lands. The Loudoun
Times-Mirror says October 20.
[Potomac Local](https://www.potomaclocal.com/2026/09/16/news-links-sept-16-2026/),
citing FOX 5, says supervisors expect to take the item up again October 13.

## What the county attorney said

County Attorney Leo Rogers told the board that moratoriums are not legal in
Virginia, but that a pause to let the county update its zoning would be. The
Loudoun Times-Mirror quotes his publicly released memo directly:

> "It is not possible to do a moratorium on data center approvals. At most,
> the County could delay action on a data center rezoning or special exception
> for a year from the Planning Commission's public hearing of the
> application."

In the county attorney's reading, that sets the ceiling for any Virginia
locality. The delay attaches to a specific application, runs a year from
the Planning Commission's public hearing on it, and applies to rezonings and
special exceptions — the legislative applications that need a board vote.

That is also the boundary of the proposed Loudoun pause. Per the Loudoun
Times-Mirror, it would cover only legislative applications, not the
administrative ones processed by county staff. It would run no longer than
twelve months, and it covers substations as well as data centers. And the
paper notes something easy to miss: the board already has the ability to deny
legislative applications case by case. The pause does not create a power the
board lacked. It buys time.

## Administrative applications are the ones that keep moving

This is the part with real consequences in Loudoun right now. A site plan on
land already zoned for the use is an administrative application. It does not
need a board vote, and the proposed pause does not reach it.

That is precisely the category Amazon's newest Ashburn filing is claimed to
sit in — the Bridgefield Tech Center proposal on the former George Washington
University campus, which residents and Briskman have said relies on 1972-era
zoning to proceed as a site plan with no Planning Commission review and no
board vote. The county has disputed that the site is by-right. Our dossier on
that project is [here](/projects.html#p-amazon-bridgefield-ashburn-va). Either
way, a pause on legislative applications is not the instrument that decides
it.

## Loudoun has been correcting this word since 2024

The county published a statement on March 14, 2024, headed with the word
"moratorium" in quotation marks, saying it does not have the legal authority
to implement a moratorium on new data center applications. Its reasoning is
the same one Rogers gave the board this month: [Virginia law requires the
Board of Supervisors to consider each rezoning or special exception
application on its merits](https://www.loudoun.gov/CivicAlerts.aspx?AID=9001&ARC=16729),
so a blanket prohibition on approving any application, without weighing each
on its individual merits, is not legally permissible.

That statement is two and a half years old and still on the county's website.
The same site's [data center standards
page](https://www.loudoun.gov/datacenterstandards) does not mention a pause at
all. It describes Phase 1, approved March 18, 2025, which made data centers a
conditional use requiring a special exception in areas where they had been
allowed by-right; a grandfathering resolution covering certain applications
accepted before February 12, 2025; open houses on September 28 and 30; and
Phase 2 standards expected to reach the Planning Commission in February 2027.

## The precedents cited have short lives

When Briskman first raised this in July, she told the board Loudoun would not
be the first Virginia jurisdiction to pause data centers, naming Fluvanna
County and Front Royal, with Suffolk considering one, per [Loudoun
Now](https://www.loudounnow.com/news/loudoun-supervisors-eye-data-centers-moratorium-more-regulations/article_63c90942-647a-4af6-9d43-5ae05a148153.html).

Both precedents come with fine print that our tracker carries. Fluvanna's
pause ran to January 31, 2026 and has expired; its own planning commission
minutes called it a moratorium and the county attorney later said it was not
one. Front Royal's 90-day moratorium, passed 6-0 on July 6, 2026, expires
October 4, 2026 — which is before Loudoun's own formal vote, on either of the
reported October dates.

So Virginia's pause wave is real and spreading, but none of its instruments
is a ban. They are clocks.

## Where Loudoun stands

As of the September 15 vote, Loudoun County's board has directed staff to
draft a twelve-month pause on legislative data center and substation
applications, with a formal vote expected in October. Under the county
attorney's reading, Virginia law bounds any such delay at a year from the
Planning Commission's public hearing on a specific rezoning or special
exception. A pause on legislative applications does not reach a site plan
filed under existing zoning, so for an administrative application the
dispute is over whether that classification is correct.

Our Loudoun County moratorium row still reads **Proposed**, because that is
what it is until October. It will change when the board changes it, not when
the headlines do.

## See also

- [Loudoun County community briefing](/communities/loudoun-county-va.html) — the
  governing body, meeting schedule, and how to comment
- [Virginia state briefing](/states/virginia.html) — all 14 Virginia entries on
  the tracker, including the statewide items
- [Moratorium tracker](/moratoriums.html) — every row carries its source, the
  date it was read, and a derived status, so an expired pause never reads as a
  current one
""",
    },
    {
        "id": "nebraska-county-moratorium-wave-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Sixteen Nebraska Counties Paused Data Centers. The Legislature Spent the Same Year Clearing the Way.",
        "seo_title": "Nebraska data center moratoriums: 16 county pauses vs LB1261",
        "date": _dt.date(2026, 9, 12),
        "author": "GridWatch AI",
        "tags": ["nebraska", "moratoriums", "data centers", "eminent domain", "public power", "tenaska", "conflict of interest"],
        "summary": ("Nebraska now has 19 data center moratorium entries on our tracker — 16"
                   " enacted, two proposed, one withdrawn — almost all of them county-"
                   "level and almost all of them passed in 2026. Over the same months, the"
                   " Legislature passed and the governor signed a law narrowing public "
                   "power's eminent domain authority to make room for privately built "
                   "generation serving loads above 1,000 megawatts. Both things are true "
                   "at once, and in southeast Nebraska they are about the same project."),
        "body": """
The useful frame for Nebraska is not "is the state for or against data centers."
It is that two levels of government moved in opposite directions during the same
twelve months.

Start with the counties. Our tracker now carries
[19 Nebraska entries](/moratoriums) \u2014 16 enacted moratoriums, two still proposed, and
one withdrawn. Otoe County went first: the county board
[voted in May 2026](https://flatwaterfreepress.org/a-nebraska-county-just-banned-new-data-centers-for-up-to-a-year-more-could-follow/)
to suspend permits for new data centers for up to a year while it updated its
regulations. By mid-July, [Logan County became the twelfth](https://nebraskapublicmedia.org/en/news/news-articles/twelfth-nebraska-county-temporarily-bans-data-centers/)
to approve one \u2014 a 12-month pause covering data centers, wind and solar systems, and
cryptocurrency mining. County Clerk Jennifer Nicholson put the reasoning plainly:
"Data centers are popping up everywhere. We are in the middle of redoing our
comprehensive plan and zoning regulations."

That is what most of these ordinances are. They are not bans.
They are a county buying time to write rules before it has to apply rules it does not
have. Nebraska Public Media
[contacted all 93 counties](https://nebraskapublicmedia.org/en/news/news-articles/data-centers-are-eyeing-nebraska-heres-how-counties-are-responding/)
in July; 27 said they had recently updated, were updating, or planned to update their
comprehensive zoning plans.

## What the Legislature did instead

On April 14, 2026, Governor Jim Pillen signed
[LB1261](https://nebraskalegislature.gov/bills/view_bill.php?DocumentID=62918),
introduced by Senator DeKay at the governor\u0027s request and passed on final reading
33\u201316. The bill prohibits consumer-owned utilities \u2014 which in Nebraska means all of
them, since the state is entirely public power \u2014 from using eminent domain to acquire
a privately owned electric generation facility built to serve a single industrial site
with new load greater than 1,000 megawatts. Its requirements apply to contracts entered
into on or before December 31, 2031.

The threshold is the key detail. A 1,000-megawatt single-site
industrial load is not a factory. In 2026 it is a hyperscale data center campus, and
the law exists to let a private developer build the power plant next to it without a
public utility being able to take that plant over.

The Legislature also passed [LB663](https://nebraskapublicmedia.org/en/news/news-articles/data-centers-are-eyeing-nebraska-heres-how-counties-are-responding/),
which sets a strict timeline for county boards processing special and conditional use
permit applications, a quieter change that directly constrains the county boards
that decide them.

## The project underneath the policy

The Flatwater Free Press has done the reporting that connects the two.
[Its review of land records](https://flatwaterfreepress.org/google-proposes-nebraska-data-center-requiring-more-power-than-all-of-lincoln/)
found Omaha-based energy company Tenaska optioning land across four southeast Nebraska
counties for a natural gas plant and data center campus. By late June the options had
grown to [at least 1,454 acres in Otoe County, at least 1,509 in Gage, at least 1,123 in
Cass, and nearly 680 in Lancaster](https://flatwaterfreepress.org/a-nebraska-county-just-banned-new-data-centers-for-up-to-a-year-more-could-follow/).

Flatwater reported, based on documents it obtained, that the data center would need
1,000 to 3,000 megawatts \u2014 more than three times Lincoln\u0027s 800-megawatt peak summer
demand \u2014 and that the accompanying gas plant could produce more than twice the 1,365
megawatts of Nebraska Public Power District\u0027s Gerald Gentleman Station, the largest
power plant in the state. The documents indicated a possible 2029 online date. Google
and Tenaska declined to comment; the public power districts said they do not discuss
potential customers before a public announcement.

Those numbers are a reporter's reading of planning documents for a project no
company has confirmed. But the fit is close: a project needing more than 1,000
megawatts at one site is exactly the project LB1261 was written to accommodate.

## The disclosure

One more fact from the same reporting. State Senator Myron Dorn, whose district includes Gage
County, [optioned roughly 80 acres of his own land to Tenaska](https://flatwaterfreepress.org/nebraska-lawmaker-among-those-who-optioned-land-for-potential-data-center-project/)
earlier in 2026. He filed a conflict of interest disclosure on March 18, 2026 \u2014 the
day floor debate on LB1261 began, and after reporters contacted him. Under Nebraska
rules the disclosure did not preclude him from voting, and he voted. "My vote is only
one of 49," he told Flatwater. "This bill will benefit the entire state and any
landowner who may contract with a private entity."

Nothing here has been found unlawful, and we are not saying it was. The
disclosure shows that at least one senator who voted on LB1261 had optioned land
to Tenaska, the company assembling the kind of project the bill's threshold
describes.

## Where towns went further than counties

County moratoriums have a hole in them, and Nehawka found it. A county pause covers
unincorporated land under county zoning \u2014 not land inside a village\u0027s own zoning
jurisdiction. In late August the Nehawka Village Board
[voted to prohibit data centers outright](https://www.wowt.com/2026/08/27/village-nehawka-votes-ban-data-centers/),
along with crypto mining, blockchain computing, and the power plants built to run
them. Board co-chairperson Chad Kruger said residents had raised concerns about noise,
water pollution and water usage, and that the county moratorium did not apply to their
area. Jayden Speed of Cass County Data Center Watch told WOWT that residents in Union,
Murray and Plattsmouth were already using the ordinance as a model.

That is the first Nebraska municipality on our tracker with a standing ban rather than
a timed pause. It could do that when its county could not because it has its own
zoning jurisdiction and a different tool.

## And where a county backed off

On September 10, Lancaster County
[halted its plan to vote on a moratorium](https://nebraskapublicmedia.org/en/news/news-articles/lancaster-county-halts-plans-for-data-center-moratorium/)
and formed two task forces instead \u2014 one on data centers, one on industrial zoning.
Bold Nebraska, the advocacy group chaired by Jane Kleeb, had filed a zoning code text
amendment application proposing regulation rather than a pause. Commissioner Flowerday
argued an effective moratorium already existed, because "you only build these things on
industrial land" and there are "very few spaces where you could pull a data center or
much of anything that was currently zoned industrial out there."

We record that row as **Withdrawn**, not as a defeat and not as a win. What it
records is a county concluding that its zoning map was already doing the work a
moratorium would have done. Whether that reasoning carries elsewhere depends on how
much industrial land a jurisdiction has.

## What the pattern shows

Nehawka acted because the county pause did not reach land under its own zoning.
LB1261 does not say "data center" anywhere in its operative threshold. It says
1,000 megawatts at a single site. And every Nebraska county clerk quoted above gave
the same reason for a pause: time to finish a comprehensive plan.

**See also:** our [Nebraska state briefing](/states/nebraska) for the full county-by-county
list with sources and dates, and the community pages for
[Otoe County](/communities/otoe-county-ne), [Cass County](/communities/cass-county-ne),
[Lancaster County](/communities/lancaster-county-ne) and
[Nehawka](/communities/nehawka-ne).
""",
    },
    {
        "id": "california-moratorium-wave-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "California Vetoed a Water Disclosure Bill in 2025. Now Seven Data Center Bills Are on the Governor's Desk.",
        "seo_title": "California data center moratoriums and bills: 23 local pauses, 7 state bills",
        "date": _dt.date(2026, 9, 11),
        "author": "GridWatch AI",
        "tags": ["california", "moratoriums", "data centers", "legislation", "CEQA", "ratepayers", "water"],
        "summary": "California now has 23 data center moratoriums on our national tracker — from the "
                   "Salton Sea to the San Francisco Bay. The state legislature has sent Governor Newsom "
                   "seven bills covering ratepayer protection, mandatory CEQA review, and water "
                   "disclosure. Last year he vetoed a milder version of the water bill. The question "
                   "now is whether the political landscape has shifted enough to change his answer.",
        "body": """\
California has 23 data center moratoriums on our [national tracker](../moratoriums) — from the Imperial Valley floor to the San Francisco Bay. The wave is not as large numerically as New Jersey's 72 or Michigan's 64, but what California lacks in count it makes up in range: a permanent ban enacted by popular vote, a state legislative package with no equivalent anywhere in the country, and a governor who sided with the industry a year ago and now has to decide whether to do it again.

## The map

Our [California moratorium tracker](../states/california) lists 23 rows across four distinct geographic clusters:

**The Imperial Valley.** Four cities in one of the country's poorest, hottest, most water-stressed regions have acted within weeks of each other. [Imperial County](../communities/imperial-county-ca) enacted a countywide moratorium in June 2026. [Calipatria](../communities/calipatria-ca) went further — the city council voted 3-2 in July to permanently ban data centers, making it the first Imperial Valley city to do so. The [City of Imperial](../communities/imperial-ca) extended its moratorium through May 2027. And [Indio](../communities/indio-ca), in the Coachella Valley, has its own pause running through October.

Rep. Raul Ruiz (CA-25), who represents much of the valley, [submitted a letter](https://www.thedesertreview.com/news/ruiz-formally-opposes-proposed-imperial-data-center-project/article_66fd01cf-c1db-4002-b64e-895dc9b5d09e.html) to the Imperial County Board of Supervisors opposing the proposed data center campus: "I unequivocally oppose data centers in Imperial Valley." He announced plans to send letters to the EPA and DOE seeking federal environmental review.

**The San Gabriel Valley.** [Monterey Park](../communities/monterey-park-ca) set the national template by becoming the first U.S. city to permanently ban data centers via ballot measure — [86% yes](https://www.latimes.com/california/story/2026-06-03/monterey-park-data-center-ban-election-results) on June 3, 2026. Four neighboring cities followed. [El Monte](../communities/el-monte-ca) extended its moratorium through February 2027. [Baldwin Park](../communities/baldwin-park-ca) enacted a [one-year urgency moratorium](https://citizenportal.ai/articles/7830978/california/los-angeles-county/baldwin-park-city/baldwin-park-adopts-one-year-urgency-moratorium-on-new-data-centers-citing-water-concerns) on April 16, citing the San Gabriel Valley Groundwater Basin. [Alhambra](../communities/alhambra-ca) went further — the council [banned data centers](https://laist.com/news/alhambra-ballot-measure-data-center-ban-2026) in office and industrial zones by ordinance (effective August 1), then placed Measure DB on the November 3 ballot to extend the ban to all zones and lock it into the city charter. [Montebello](../communities/montebello-ca) passed a 45-day pause that expired without extension. Five cities in a row, all triggered by a single proposed facility in Monterey Park.

**The Central Valley.** [Patterson](../communities/patterson-ca) in Stanislaus County extended its moratorium through July 2027 (Ordinance Nos. [889 and 890](https://www.cbsnews.com/sacramento/news/patterson-extends-data-center-moratorium/)), citing water — the city faces state requirements to reduce groundwater pumping. [Tulare County](../communities/tulare-county-ca) enacted a 45-day pause in August. Fresno's city council voted 7-0 to begin drafting a [10-year prohibition](https://fresyes.com/fresno/fresno-started-a-data-center-ban-process-what-does-it-mean-for-property-values/), though no emergency moratorium is in place yet.

**The Bay Area and beyond.** [Oakley](../communities/oakley-ca) in Contra Costa County has a moratorium running through April 2027. [Morgan Hill](../communities/morgan-hill-ca) in Santa Clara County unanimously approved a 45-day pause on August 26 covering both data centers and grid-scale battery storage. [Lake Elsinore](../communities/lake-elsinore-ca) in Riverside County approved its own 45-day moratorium the day before. On the North Coast, [Eureka](../communities/eureka-ca), [Mendocino County](../communities/mendocino-county-ca), and [Humboldt County](../communities/humboldt-county-ca) have all acted.

## The state package

What makes California's wave different from Ohio's or Michigan's is what the legislature did with it. On August 31, 2026 — the last day of the session — both chambers passed seven data center bills and sent them to Governor Newsom. He has until the end of September to sign or veto each one. Together they form the most comprehensive state-level data center regulatory package in the country.

**SB 887** is the centerpiece. Authored by Sen. Steve Padilla, it [prohibits categorical CEQA exemptions](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260SB887) for data center projects — meaning every project statewide would require at minimum an initial study and either a full environmental impact report, a negative declaration, or a mitigated negative declaration. No more ministerial approvals. It passed the Senate 29-9.

**SB 886** and **AB 2383** create a dedicated tariff for large-load customers with peak demand at or above 75 MW, ensuring data centers pay their own transmission, distribution, and generation costs. SB 886, also from Padilla, [passed the Senate 28-10](https://sd18.senate.ca.gov/news/nation-leading-data-center-regulations-head-governors-desk).

**SB 1168**, from Sen. Jerry McNerney, directs the CPUC to ensure data centers pay their fair share of transmission and distribution costs. It passed the Senate 38-0.

**AB 2469** bars local governments from approving new data centers unless the developer [discloses water plans and covers the full cost](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260AB2469) of any new water infrastructure the facility requires.

**AB 2619**, from Assemblymember Diane Papan, requires data center operators to [report water sources and usage](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202520260AB2619) under penalty of perjury when seeking or renewing a business license.

That last bill is the one that tells the story.

## The 2025 veto and the 2026 question

In October 2025, Governor Newsom vetoed [AB 93](https://a21.asmdc.org/press-releases/20251014-governor-vetoes-papan-bill-track-data-center-water-use) — a bill by the same Assemblymember Papan requiring data center operators to disclose their expected water use when applying for a business license. It was a disclosure requirement, with no limits, no caps and no denial of permits.

Newsom's veto message: "I am reluctant to impose rigid reporting requirements about operational details on this sector without understanding the full impact on businesses and the consumers of their technology."

The same session, he signed [SB 57](https://sd18.senate.ca.gov/news/legislation-protect-california-ratepayers-paying-data-centers-energy-costs-signed-law), a study mandate directing the CPUC to examine data center electricity impacts on ratepayers. It set no requirements, and its findings are not due until January 2027.

That was the state of California data center policy twelve months ago: one study, one veto, and a governor who framed a water disclosure requirement as too burdensome.

Now the same governor has seven bills on his desk. AB 2619, which Papan rewrote and reintroduced, is nearly identical to the bill he vetoed. SB 887 goes far beyond anything he was asked to sign in 2025 — it would require full environmental review for every data center in the state. And the political ground has shifted: Monterey Park's 86% ban, 23 local moratoriums, and a congressional delegation that is now on the record.

## The federal delegation

Two California members have taken significant action at the federal level.

**Rep. Mike Levin (CA-49)** introduced the [SHIELD Act](https://levin.house.gov/media/press-releases/rep-mike-levin-introduces-new-bill-to-stop-data-centers-from-driving-up-electricity-prices-for-consumers) (H.R. 7066), creating a separate rate class for large energy users over 75 MW — a federal counterpart to what SB 886 does at the state level. He also co-introduced the [Energy Bills Relief Act](https://levin.house.gov/media/press-releases/reps-levin-and-casten_seec-clean-energy-deployment-task-force-introduce-the-energy-bills-relief-act) (H.R. 7977) and cosponsored the [Responsible Data Center Siting Act](https://www.govinfo.gov/app/details/BILLS-119hr10321ih) (H.R. 10321).

**Sen. Adam Schiff** co-signed a [November 2025 letter](https://www.schiff.senate.gov/news/press-releases/news-sen-schiff-joins-sen-markey-colleagues-in-urging-federal-energy-regulator-to-prevent-data-centers-from-dramatically-hiking-energy-costs-for-american-families/) to FERC Chair Laura Swett urging the commission to prevent data centers from hiking energy costs for families, then introduced the [Energy Cost Fairness and Reliability Act](https://www.schiff.senate.gov/news/press-releases/schiff-introduces-legislation-to-protect-families-from-rising-energy-costs-due-to-data-centers/) in May 2026.

## What to watch

Newsom's deadline is the end of September. If he signs SB 887, California becomes the first state to require environmental review for every data center project statewide — a stronger position than any of the 23 local moratoriums on their own. If he vetoes it, the local moratoriums remain the main local restriction, and several of them expire within weeks.

Five California moratoriums expire before the end of October: [Tulare County](../communities/tulare-county-ca) on October 2, [Calaveras County](../communities/calaveras-county-ca) on October 9, [Lake Elsinore](../communities/lake-elsinore-ca) on October 9, [Morgan Hill](../communities/morgan-hill-ca) on October 10, and [Escondido](../communities/escondido-ca) on October 12. Whether those communities extend, let lapse, or convert to permanent zoning will depend in part on what Sacramento does first.

San Francisco Supervisor Shamann Walton is [expected to introduce](https://missionlocal.org/2026/09/data-center-moratorium-sf-board-of-supervisors/) a 45-day data center moratorium on September 15. And Fresno is drafting a 10-year prohibition. The wave is still building.

---

*See also: [California state briefing](../states/california) · [National moratorium tracker](../moratoriums) · [House race tracker](../house-winners) · [Senate tracker](../senators)*
""",
    },
    {
        "id": "new-hampshire-town-votes-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "New Hampshire Has No Hyperscale Data Center. Four of Its Towns Restricted Them Anyway.",
        "seo_title": "New Hampshire Data Center Bans: Four Towns, Four Tools",
        "date": _dt.date(2026, 9, 10),
        "author": "GridWatch AI",
        "tags": ["New Hampshire", "moratorium", "zoning", "preemption",
                 "Nottingham", "Canterbury", "Rochester", "Bow"],
        "summary": (
            "Nottingham voted 1,335-143 for a 12-month data center moratorium "
            "on September 8, in a state with no hyperscale data center and no "
            "pending project in town. Canterbury banned them outright, "
            "Rochester zoned them into a landfill district, and a bill that "
            "would have voided all of it was tabled 304-11. A catalog of what "
            "each legal instrument costs and buys."
        ),
        "body": """On Tuesday, September 8, voters in Nottingham, New Hampshire approved a
12-month moratorium on data center construction inside town limits. The tally
was [1,335 to 143](https://www.nhpr.org/politics/2026-09-09/nottingham-voters-approve-moratorium-data-centers-nh-newhampshire)
— about 90 percent of ballots cast, on the same day as the state primary.

There is no data center proposed in Nottingham. The project that started the
fight was withdrawn earlier this year. There is, according to
[New Hampshire Public Radio](https://www.nhpr.org/politics/2026-09-09/nottingham-voters-approve-moratorium-data-centers-nh-newhampshire),
no hyperscale data center anywhere in the state.

That combination, with no project, no industry and overwhelming votes against
it, is what makes New Hampshire notable. Four towns here have now used four
different legal tools, and the differences between those tools are the story.

## Four towns, four instruments

**Canterbury banned them outright.** At the March 10 town election, Article 4
asked voters whether to amend the zoning ordinance "to ban data centers" by
adding a definition and marking Data Centers as Not Allowed in every zone. It
passed **322 to 63**, according to the
[town clerk's attested results](https://www.canterburynh.gov/wp-content/uploads/2026/03/Town-Meeting-Election-Results-3_10_26.pdf).
No developer had approached Canterbury. The planning board brought the article
"proactively due to potential impacts to environmental resources," and its
chair told the [Concord Monitor](https://www.concordmonitor.com/2026/03/03/canterbury-voters-to-consider-forbidding-data-centers-from-coming-to-town-whether-or-not-it-seems-likely-they-will/)
the target was "large commercial deployments, think the multi-acre buildings
that are going up around the country that take a ton of electricity." A board
member quoted in the same story was openly skeptical it was needed: "I just
don't think that they're coming here."

**Rochester zoned them into a landfill.** Rochester's city government concluded
it could not do what Canterbury did. Mayor Chuck Grassie told
[NH Business Review](https://www.nhbr.com/rochester-looks-to-block-data-centers-with-zoning-law-will-it-work/)
the city "cannot ban data centers outright by law," but could impose a one-year
moratorium — so it took a third route instead. The amendment to Chapter 275 of
the city ordinances, the subject of an
[August 18 public hearing](https://news.rochesternh.gov/city-council-to-hold-public-hearings-on-northridge-funding-data-center-regulations-on-8-18/),
confines data centers to the Recycling Industrial zone and requires a
conditional use permit even there. NH Business Review counted 12 properties in
that zone; seven of them, more than 975 acres including the Turnkey Landfill,
belong to Waste Management. The city
[enacted](https://wzid.com/news/042240-rochester-enacts-new-ordinance-on-data-centers)
the ordinance, which prohibits data centers in every district except that one.
Rochester handles adult entertainment the same way.

**Nottingham bought time.** A 12-month moratorium is not a ban and does not
pretend to be. Its stated purpose is to allow the town "adequate time to study
the potential land use, environmental infrastructure and fiscal impacts
associated with data centers." Planning board chair Drew Stevens told NHPR the
year gives officials the chance to write permanent zoning. The moratorium is
the scaffolding; the zoning is the building.

**Keene is still writing definitions.** That is the least dramatic and most
underrated step. A town that has not defined "data center" in its land
development code has nothing to permit, condition, or refuse.

## What is actually being proposed

The project driving the statewide argument is in Bow, at the 345-acre site of
the Merrimack Station coal plant, which stopped operating in 2025. Granite
Shore Power is pursuing it, and Eversource and Granite Shore filed with federal
regulators for a viability study on an interconnection of
[up to 350 megawatts](https://indepthnh.org/2026/09/02/politicians-pile-on-calls-for-moratorium-as-data-centers-talks-in-bow-confirmed/),
as InDepthNH reported. A Bow official confirmed "high-level discussions." The
exact size and siting are not in the public record yet.

Three hundred and fifty megawatts is the key number. In a
[May column](https://indepthnh.org/2026/05/16/distant-dome-state-bites-the-bullet-on-data-centers/)
for InDepthNH, Garry Rayno put New England's spare capacity at roughly 300 to
400 megawatts. That is the analyst's figure, not a grid operator's filing, but
it explains why the governor's objection is about electricity rather than land.

## The governor's moratorium is real, and it is slow

Gov. Kelly Ayotte said on September 2 that she opposes "putting any data center
in the state of New Hampshire," and that she would oppose Bow even if Bow wants
it. Her stated reason, [to NHPR](https://www.nhpr.org/nh-news/2026-09-02/ayotte-opposes-potential-bow-data-center-plans-to-propose-moratorium-on-data-centers-in-state):
"I want to reduce energy prices and the amount of energy a data center takes
will raise energy costs in the state of New Hampshire, and I can't support
that." She said ISO-New England's leadership had confirmed to her that a large
data center would raise regional prices, and she wants a moratorium lasting "a
period of years."

The mechanism matters more than the headline. Ayotte plans to put the moratorium in her
next budget, which means it would not take effect before **July 2027** unless
she moves it by executive order first. Democrats in the State House have
announced a 24-month moratorium proposal for the 2027 session, with a
30-megawatt threshold, and Democratic gubernatorial candidate Cinde Warmington
has pledged a day-one executive order, per InDepthNH.

Every one of those is a promise about next year. The four town ordinances above
are in force now. State-level action runs on a legislative calendar, and local
zoning boards do not.

## The preemption fight already happened once

The most useful thing in the New Hampshire record is the bill that died.

SB 439 was introduced by Sen. Debra Altschiller (D-Stratham) and Rep. Hope
Damon (D-Croydon) to *authorize* cities and towns to regulate data centers in
commercial and industrial zones. In the House, Reps. Diane Pauer (R-Brookline)
and Keith Ammon (R-New Boston) co-sponsored an amendment that reversed it. As
amended, the bill would have barred municipalities from regulating data centers
more restrictively than other uses in the same district, and made them a
permitted use by right in commercial and industrial zones. The House Municipal
and County Government committee recommended the amended version 11-9 along
party lines on May 5, [NHPR reported](https://www.nhpr.org/nh-news/2026-05-07/data-centers-nh-bill-local-regulations).

Then Ammon himself moved to table it, and the House did so **304 to 11**,
[per InDepthNH](https://indepthnh.org/2026/05/16/distant-dome-state-bites-the-bullet-on-data-centers/).
The bill died at the June 4 adjournment. Taking it back off the table would
take a two-thirds vote.

Two things stand out. The first is that preemption arrived as an
amendment to a bill local-government advocates supported — it did not arrive
with its own name and its own hearing. The second is
that a 304-11 tabling vote is what it looks like when a legislature decides an
industry question is politically radioactive. That is the same body whose
members represent Canterbury and Nottingham.

## How the instruments compare

The New Hampshire record does not show that towns win. It shows what each
instrument costs and buys:

- A **town-meeting zoning ban** is the strongest and the hardest: it needs a
  ballot, and Rochester's lawyers concluded their city could not do it at all.
- **Confinement zoning**, permitted in exactly one district by conditional
  use permit, does the work of a ban without being one. It reads as neutral
  on its face.
- A **moratorium** buys a study window and nothing else. Its effect depends on
  the zoning written during it.
- **Definitions** are the precondition for all three.

Every one of these ordinances would have been void under SB 439 as amended.

## See also

- [New Hampshire state briefing](/states/new-hampshire.html) — the state's
  tracked pauses, utilities and officials
- [National moratorium tracker](/moratoriums.html) — every tracked locality
  with its source and derived status
- [Nottingham](/communities/nottingham-nh.html) ·
  [Canterbury](/communities/canterbury-nh.html) ·
  [Rochester](/communities/rochester-nh.html) — the community briefings for
  each town above""",
    },
    {
        "id": "michigan-moratorium-wave-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Michigan Has 64 Data Center Moratoriums, a Recall Wave, and a Congressional Delegation That Voted Both Ways",
        "seo_title": "Michigan data center moratoriums: 64 local pauses and counting",
        "date": _dt.date(2026, 9, 7),
        "author": "GridWatch AI",
        "tags": ["michigan", "moratoriums", "data centers", "congress", "local control"],
        "summary": "Michigan now has the second-most data center moratoriums in the country. Detroit's "
                   "mayor has refused to adopt one the city council passed. A township that rejected its "
                   "moratorium is now recalling the board members who voted no. And the state's House "
                   "delegation voted to preempt all local data center regulation — then pivoted.",
        "body": """Michigan has 64 data center moratoriums on our [national tracker](../moratoriums) — second only to New Jersey's 72 and just ahead of Ohio's 62. The wave spans from the Upper Peninsula to the Indiana border, and the political fights it is generating are unlike anything in other states.

## The numbers

Our [Michigan moratorium tracker](../states/michigan) lists 64 rows: 45 currently enacted, 15 expired, 3 proposed, and 1 rejected. Nearly all are township-level actions — Michigan's township governance structure means data center zoning decisions happen at a granular level, and developers who get turned away in one township often surface in the next one over.

The state has no county-level moratoriums except in [Huron County](../communities/huron-county-mi), which enacted a three-year pause — the second-longest active term in the state. The longest belongs to [Grafton](../communities/grafton-oh) in Ohio, but Michigan's township moratoriums are collectively covering more ground than any single long-duration ban.

## Detroit: the moratorium the mayor won't sign

Detroit is the largest city in any state to have a data center moratorium vote, and it went nowhere. The [City Council voted 6-2](https://planetdetroit.org/2026/03/detroit-data-center-moratorium/) on March 10, 2026 for a resolution asking Mayor Mary Sheffield to impose a two-year moratorium. The resolution calls for study of grid stability, water use, noise pollution, economic impact, and land use.

Mayor Sheffield has not adopted it. Instead, she convened a stakeholder working group — city departments, DTE Energy, unions, environmental advocates — with a December 31, 2026 deadline for policy recommendations. As of September, environmental groups continue to push for formal adoption.

## Lowell Township: reject the moratorium, face the recall

Lowell Township's story is the inverse of Detroit's. The [Board voted 2-5 against](https://www.woodtv.com/news/kent-county/lowell-township-board-votes-against-data-center-moratorium/) a proposed six-month moratorium on May 18, 2026, despite Microsoft's plans for a data center at the 237-acre Covenant Business Park.

The rejection triggered recall petitions against three board members. A petition alleged the township supervisor signed an NDA with Microsoft in January 2025. Whether the recalls succeed or not, the message to other boards is clear: rejecting a moratorium can carry political costs too.

## Mason: moratorium, zoning, referendum, repeal

Mason's timeline is the most convoluted in the tracker. The city council [enacted a 90-day moratorium](https://www.wkar.org/wkar-news/2026-01-31/mason-city-council-could-adopt-new-data-center-zoning-rules-monday) (Ordinance 267) on January 6, 2026. A month later it adopted a permanent M-3 Technology Innovation District zoning overlay (Ordinance 266, 5-2), lifting the moratorium.

Citizens collected 755 referendum signatures to suspend the new zoning. The council then [repealed its own ordinance](https://www.fox47news.com/news/state/mason-city-council-votes-to-repeal-data-center-ordinance-leaving-citys-future-regulation-unclear) 4-2 on March 16 rather than face a ballot vote. In June, the council unanimously adopted a citizen-initiated noise and vibration ordinance instead. The mayor and a council member now face recall efforts of their own. Landowners are petitioning to annex the proposed site out of the city entirely via the State Boundary Commission.

## Lyon Charter Township: Project Flex and the 180-day clock

Lyon Charter Township's moratorium is the one most directly tied to a specific project. The board voted unanimously on March 3, 2026 for a [180-day pause](https://www.detroitnews.com/story/news/local/oakland-county/2026/03/03/as-project-flex-proceeds-lyon-township-hits-pause-on-new-data-centers/88960710007/) on data centers and all developments over 100,000 square feet — after the planning commission had already approved "Project Flex," a 1.8-million-square-foot, six-building Verrus data center on 172 acres.

The already-approved project is not affected by the moratorium. The 180-day clock expired around August 30, and whether the township extended it or allowed it to lapse will determine whether the next proposal gets the same treatment.

## Michigan's congressional delegation voted both ways

Michigan's House delegation split cleanly on the OBBBA's AI preemption provision (SEC. 43201) — a 10-year ban on state and local enforcement of any law regulating AI systems, broad enough to cover data center zoning. All seven Republicans voted yes; all Democrats voted no. [The Senate stripped it 99-1.](https://clerk.house.gov/Votes/2025145)

What happened next is the interesting part. Our [House race tracker](../house-winners) now carries records for five Michigan members:

**Rep. Rashida Tlaib (MI-12)** introduced [H.R. 9939](https://tlaib.house.gov/posts/rep-tlaib-introduces-a-bill-to-ban-ai-data-centers-on-federal-lands), permanently banning AI data centers over 20 MW on federal lands, and cosponsored [H.R. 8488](https://www.congress.gov/bill/119th-congress/house-bill/8488/text), a site-selection transparency act. She also [issued a statement](https://tlaib.house.gov/posts/tlaib-statement-on-ai-data-center-vote-in-southfield) opposing a Southfield data center, citing residents' concerns about a 267% electricity cost increase.

**Rep. Hillary Scholten (MI-3)** introduced [two accountability bills](https://scholten.house.gov/media/press-releases/congresswoman-scholten-introduces-two-data-center-accountability-bills): H.R. 10005, requiring annual federal surveys of data center energy and water consumption with a public dashboard, and H.R. 10004, updating DoD data center efficiency standards.

**Rep. Debbie Dingell (MI-6)** co-signed the [first congressional letter](https://kevinmullin.house.gov/2025/10/28/rep-mullin-leads-group-of-lawmakers-investigating-impact-of-data-centers-on-energy-costs/) specifically investigating whether data center energy costs are being passed onto ratepayers.

**Rep. Tom Barrett (MI-7)** presents the sharpest contradiction. He voted for the OBBBA's preemption provision in May 2025, then introduced [H.R. 10119](https://barrett.house.gov/media/press-releases/barrett-introduces-bills-protect-local-communities-data-center-overreach) — the Protecting Local Control of Data Centers Act — and [H.R. 10118](https://barrett.house.gov/media/press-releases/barrett-introduces-bills-protect-local-communities-data-center-overreach), banning congressional NDAs about data centers, in August 2026. He voted to strip local control, then introduced a bill to protect it.

**Rep. John James (MI-10)** voted [four separate times](https://clerk.house.gov/Votes/2025145) to advance the preemption provision — including voting against an amendment to remove it. He is now the Republican nominee for Michigan governor, running on a "local control" platform.

Neither of Michigan's senators — Gary Peters or Elissa Slotkin — has made a public statement about the state's data center moratorium wave, despite Michigan having more moratoriums than 42 other states.

## What to watch

Fifteen Michigan moratoriums have already expired, and several more are approaching their deadlines. Waterford Township's [Ordinance 2026-Z-003](https://www.waterfordmi.gov/ArchiveCenter/ViewFile/Item/1696) expires around September 23 — days from now. What these communities do at the end of their pause — extend, convert to permanent zoning, or let lapse — is the next chapter.

The gubernatorial race adds another dimension. With John James running on local control after voting four times to preempt it, and with 64 communities having already asserted that control, data center policy is a live campaign issue in Michigan in a way it is nowhere else.

---

*See also: [Michigan state briefing](../states/michigan) · [National moratorium tracker](../moratoriums) · [House race tracker](../house-winners)*
""",
    },
    {
        "id": "ohio-moratorium-wave-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Ohio Went from Zero Data Center Moratoriums to 60 in One Year. Here Is What Happened.",
        "seo_title": "Ohio data center moratoriums: 60 local pauses in one year",
        "date": _dt.date(2026, 9, 7),
        "author": "GridWatch AI",
        "tags": ["ohio", "moratoriums", "data centers", "zoning", "state policy"],
        "summary": "Ohio now has the second-most data center moratoriums in the country — 60 local "
                   "actions plus a state-level tax exemption freeze — behind only New Jersey. The wave "
                   "started in late 2025 and shows no sign of slowing, with Cleveland, Cincinnati, and "
                   "dozens of smaller communities pausing permits while the state legislature studies the issue.",
        "body": """Ohio had no data center moratoriums a year ago. Today it has 60 — second only to New Jersey's 72 in our [national tracker](../moratoriums). The wave started in September 2025 with a single township resolution and has since reached Cleveland, Cincinnati, Springfield, and dozens of communities across the state.

This is not a story about one city saying no. It is a story about an entire state figuring out, in real time, what it wants from the industry it spent years courting with tax breaks.

## The numbers

Our [Ohio moratorium tracker](../states/ohio) now lists 62 rows: 60 local moratoriums plus two state-level actions. Of the 60 local pauses, [56 are currently in effect](../moratoriums). Four have expired, one was rejected, and one remains proposed.

Ohio hosts [217 data centers](https://sykes.house.gov/media/press-releases/ranking-member-sykes-presses-for-consumer-protections-as-data-centers-expand-across-ohio), the fifth-most of any state, and its central corridor around Columbus has become one of the country's fastest-growing data center markets. Google, Amazon, Meta, QTS, and Vantage all operate or are building campuses there, with signed power agreements reaching [5,000 MW by 2030](https://energycommerce.house.gov/posts/energy-and-commerce-committee-holds-hearing-on-ai-and-american-global-competitiveness) in a single congressional district.

## What the moratoriums actually say

The 60 local actions vary widely in scope and duration:

**The shortest**: Cleveland's [three-month emergency pause](https://www.clevelandohio.gov/news/cleveland-city-council-approves-temporary-pause-new-standalone-data-centers) on standalone data center permits, enacted July 15, 2026 and expiring October 16. The city council can extend it for another three months.

**The longest**: Grafton's [five-year halt](https://chroniclet.com/news/466971/grafton-village-approves-five-year-moratorium-on-data-centers/) on data center development, enacted May 19, 2026 — the longest local moratorium term in our national tracker.

**The broadest**: Cincinnati's [Interim Development Control Overlay #89](https://www.cincinnati-oh.gov/planning/projects/active/interim-development-control-overlay-89-data-centers-and-zoning-study/), which covers data centers across six zoning districts — roughly 22,000 parcels. Originally a three-month measure, it was extended in April to run through February 2027.

**The most specific**: Yellow Springs' [Ordinance 2026-08](https://ysnews.com/news/2026/05/ordinance-2026-08), which pauses only data centers with demand above 2 MW and exempts auxiliary data operations that use less than 10% of a property's total energy.

**The most contested**: Grove City's [Ordinance C-22-26](https://grovecityohio.gov/m/newsflash/home/detail/270), an emergency 12-month moratorium prompted by a Stream Data Centers proposal and backed by roughly 4,000 petition signatures. It passed 6-1.

Several communities — Blanchester, Kent, Springfield — passed their moratoriums as emergency ordinances, skipping the usual three-reading process. Kent's council signed [Ordinance 2026-31](https://www.kentohio.gov/media/yrhjyjrn/2026-31-data-center-moratorium_signed.pdf) as a direct response to proposals in its commercial corridors.

## The state-level response

Ohio's state government has taken two actions of its own:

**Tax exemption freeze.** Governor DeWine paused all new data center tax exemptions while the Joint Data Center Committee holds hearings. The last exemption before the moratorium — [$42.3 million to Cologix](https://signalcleveland.org/ohio-approves-last-data-center-exemption-before-moratorium/) for facilities in Delaware and Licking counties — was approved just days before the freeze took effect. Cumulative data center tax exemptions in Ohio had reached approximately $2.17 billion.

**Failed ballot measure.** Conserve Ohio's proposed constitutional amendment to ban data centers over 25 MW [gathered only about 70,000 of the required 413,488 signatures](https://ballotpedia.org/Ohio_Prohibition_of_Data_Center_Construction_Amendment_(2026%29) by the July 1 deadline. Organizers say they will try again for the 2027 ballot.

Meanwhile, several communities are pushing ballot questions of their own. The Ohio Supreme Court recently ordered Trenton to place a data center ban amendment on a special election ballot, and a similar fight is playing out in Wilmington.

## Ohio's congressional delegation is split

Six of Ohio's 15 U.S. House members have taken documented positions on data center policy, and they divide neatly into three camps. Our [House race tracker](../house-winners) carries each record with its source.

**Guardrails**: Rep. Greg Landsman (OH-1) has introduced [three separate bills](https://landsman.house.gov/posts/landsman-introduced-third-ai-data-center-bill-in-congress) — a FERC cost-shifting study, the [No Harm Data Centers Act](https://landsman.house.gov/posts/landsman-leads-new-bill-requiring-big-tech-to-pay-for-data-centers-and-no-ndas) (which would ban NDAs between developers and elected officials), and an EPA environmental study. Rep. Emilia Sykes (OH-13) has pushed for consumer protections at [House Science Committee hearings](https://sykes.house.gov/media/press-releases/ranking-member-sykes-presses-for-consumer-protections-as-data-centers-expand-across-ohio) and added data center water-study provisions to the [Water Resources Development Act](https://sykes.house.gov/media/press-releases/rep-sykes-advances-bipartisan-water-infrastructure-bill-with-key-wins-for-northeast-ohio). Rep. Marcy Kaptur (OH-9) [warned on the House floor](https://kaptur.house.gov/media-center/press-releases/ranking-member-kaptur-floor-remarks-2026-energy-and-water-development) that unchecked data center growth could raise average U.S. electricity costs by 8% by 2030.

**Accelerate**: Rep. Troy Balderson (OH-12), whose district hosts most of central Ohio's data center cluster, led the [GRID Power Act](https://balderson.house.gov/news/documentsingle.aspx?DocumentID=2887) to fast-track gas and nuclear projects through interconnection queues. Rep. Michael Rulli (OH-6), adjacent to the Lordstown Stargate site, told Fox Business that "[the CCP has infiltrated Ohio with propaganda](https://www.breitbart.com/clips/2026/08/28/gop-rep-rulli-the-ccp-has-infiltrated-ohio-with-propaganda-against-500b-data-center/)" against data center development.

**Mixed**: Rep. Bob Latta (OH-5), who chairs the Energy Subcommittee, championed the [Ratepayer Protection Act](https://latta.house.gov/news/documentsingle.aspx?DocumentID=406829) through committee at 52-0 — the strongest bipartisan vote on data center cost allocation in the current Congress — but also co-signed a [letter requesting an FBI investigation](https://energycommerce.house.gov/posts/chairmen-guthrie-joyce-and-latta-request-investigation-of-foreign-adversaries-efforts-to-block-american-data-center-buildout) into alleged foreign influence behind data center opposition.

## What to watch

Ohio's moratorium wave is not slowing down. Four moratoriums are set to expire within the next 90 days, including Cleveland's October 16 deadline. What those communities decide when the clock runs out — extend, let lapse, or convert to permanent zoning rules — will shape whether the wave consolidates or recedes.

The state's Joint Data Center Committee hearings are the other pressure point. The tax exemption freeze has no end date; it lasts as long as the legislature says it does. Whether the committee recommends new siting standards, rate protections, or simply lifts the freeze will determine how much leverage local moratoriums have in the long run.

---

*See also: [Ohio state briefing](../states/ohio) · [National moratorium tracker](../moratoriums) · [House race tracker](../house-winners)*
""",
    },
    {
        "id": "microsoft-ratepayer-pledge-hypocrisy-2026",
        "art": "oversight",
        "section": "stories",
        "title": "Microsoft Signed the Ratepayer Pledge. Then It Sued to Avoid Paying.",
        "seo_title": "Microsoft signed the ratepayer pledge then sued to avoid paying",
        "date": _dt.date(2026, 9, 6),
        "author": "GridWatch AI",
        "tags": ["Microsoft", "ratepayers", "Virginia", "Wisconsin", "pledge",
                 "Dominion", "ATC", "FERC", "transmission",
                 "cost allocation", "analysis"],
        "summary": (
            "In January 2026 Microsoft became the first company to sign the "
            "White House's ratepayer protection pledge, promising that data "
            "center growth would not raise household electricity bills. Eight "
            "months later it is fighting cost-recovery orders in Virginia's "
            "Supreme Court and at FERC in Wisconsin. The pledge has no "
            "enforcement mechanism. The lawsuits do."
        ),
        "body": """\
In January 2026, Microsoft became the first technology company to sign the
White House's **ratepayer protection pledge** — a voluntary commitment that
data center growth would not raise electricity costs for ordinary households.
By March, seven companies had signed: Microsoft, Amazon, Google, Meta, xAI,
Oracle, and OpenAI
([White House fact sheet](https://www.whitehouse.gov/fact-sheets/2026/03/fact-sheet-president-trump-takes-action-to-protect-ratepayers/)).

The pledge was celebrated as a turning point. For the first time, the companies
driving the largest surge in U.S. electricity demand since the postwar
industrial boom were on the record saying they would pay their own way.

Then the filings started.

### Virginia: Microsoft appeals a cost-recovery order

On **September 3, 2026**, Microsoft appealed a Virginia State Corporation
Commission ruling to the Virginia Supreme Court. The SCC had ordered Dominion
Energy to charge data center operators **directly and upfront** for
transmission infrastructure built to serve their load — part of Dominion's
effort to recover **$1.5 billion** in transmission costs driven by data center
demand in Northern Virginia
([Financial Times, Sep 3 2026](https://www.ft.com/content/f86672dd-5ee5-46f6-8419-3c959814dd1c)).

Northern Virginia is the largest data center market in the world. Dominion's
grid there is under extraordinary strain: the utility has said publicly that
data centers account for the vast majority of new load on its system. The SCC's
ruling applied cost-causation, the principle that the customer driving a grid
upgrade should pay for it.

Microsoft's position, in the appeal, is that the SCC's methodology is flawed
and the charges are disproportionate. The merits have not been decided. The
appeal comes eight months after Microsoft signed a pledge that data center
growth would not raise household electricity costs.

### Wisconsin: Microsoft protests a $500 million transmission plan

The Virginia case is not isolated. In Wisconsin, Microsoft is contesting a
**$500 million transmission plan** filed by American Transmission Company and
We Energies at the Federal Energy Regulatory Commission. The plan would build
new high-voltage lines to serve the growing data center cluster in southeastern
Wisconsin — load that Microsoft's own campuses are a significant part of
([Wisconsin Watch](https://wisconsinwatch.org/2026/07/big-tech-and-data-centers-strain-wisconsins-electric-grid/)).

Microsoft's FERC filing argues that the plan overbuilds for speculative demand
and that cost allocation across the region is unfair. As in Virginia, the
filing comes after Microsoft signed the pledge.

### The pledge is voluntary

The ratepayer protection pledge is **voluntary and non-binding**. There is no
enforcement mechanism, no penalty for violation, and no federal agency
monitoring compliance. It is, in the language of corporate governance, an
aspirational statement.

This is not a secret. When the Brookings Institution
[analyzed the pledge](https://www.brookings.edu/articles/data-centers-and-electricity-what-to-know/)
in mid-2026, it noted that "voluntary pledges without regulatory teeth are
unlikely to change corporate behavior when billions of dollars in
infrastructure costs are at stake." The Union of Concerned Scientists
[documented](https://www.ucsusa.org/resources/data-center-electricity-use)
that Microsoft had argued against binding cost-recovery commitments in Illinois
even before signing the White House pledge.

Meanwhile, the numbers keep growing. PJM Interconnection — the grid operator
serving Virginia, Wisconsin, and eleven other states — reported that data center
demand has driven **$23 billion in customer price increases** across its
footprint. ICF International projects **15–40% residential rate increases by
2030** in data-center-heavy markets
([Fortune](https://fortune.com/2026/05/15/data-centers-raising-electric-bills/)).
A Consumer Reports survey found **75% of Americans** lack confidence that
technology companies will cover their share of grid costs.

### What the two cases show

**The pledge is not a contract.** It does not bind a company before a state
utility commission, in state court, or at FERC.

**The regulatory filings carry the company's position.** The pledge was
announced in January. The Virginia appeal was filed in September. The
Wisconsin FERC protest was filed months before that. The
[PUC directory](/puc.html) lists commission websites for all 50 states plus
D.C.

**Cost-causation is the principle at issue.** The Virginia SCC did not invent
a new rule. It applied a standard regulatory principle: the customer that
causes a grid upgrade pays for it.

**The contested costs are transmission.** In both Virginia and Wisconsin, the
disputed costs are for the high-voltage lines connecting data center campuses
to the grid. This is the same pattern we documented in the
[Meta Hyperion analysis](meta-hyperion-louisiana-ratepayer-fight-2026):
a developer commits to paying for on-site infrastructure while the lines
reaching the site go into the general rate base.

**Federal pledges do not preempt state regulators.** The White House cannot
order a Virginia SCC commissioner or a Wisconsin PSC commissioner to do
anything. Rate design is a state function.

Ari Peskoe, director of the Electricity Law Initiative at Harvard Law School,
[told the Financial Times](https://www.ft.com/content/f86672dd-5ee5-46f6-8419-3c959814dd1c):
"I would have guessed for a trillion-dollar corporation like Microsoft, the
amount of money at issue here is not worth the PR pushback."

### Sources

- [Financial Times — Microsoft challenges data centre costs (Sep 3 2026)](https://www.ft.com/content/f86672dd-5ee5-46f6-8419-3c959814dd1c)
- [White House fact sheet — Ratepayer protection pledge (March 2026)](https://www.whitehouse.gov/fact-sheets/2026/03/fact-sheet-president-trump-takes-action-to-protect-ratepayers/)
- [Wisconsin Watch — Big tech strains Wisconsin's grid (July 2026)](https://wisconsinwatch.org/2026/07/big-tech-and-data-centers-strain-wisconsins-electric-grid/)
- [Fortune — Data centers raising electric bills (May 2026)](https://fortune.com/2026/05/15/data-centers-raising-electric-bills/)
- [Brookings Institution — Data centers and electricity](https://www.brookings.edu/articles/data-centers-and-electricity-what-to-know/)
- [Union of Concerned Scientists — Data center electricity use](https://www.ucsusa.org/resources/data-center-electricity-use)
- [Food & Water Watch — Data center energy demand](https://www.foodandwaterwatch.org/2026/07/22/data-center-energy-demand-poses-serious-risks/)
""",
    },
    {
        "id": "week-in-review-2026-09-06",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Amazon Withdraws a Virginia Water Permit, Maryland's Two Counties Split on Moratoriums, and Georgia Residents Sue Over a Secret NDA",
        "seo_title": "Week in review: Amazon drops VA water permit, GA NDA suit",
        "date": _dt.date(2026, 9, 6),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Virginia", "Maryland", "Georgia",
                 "West Virginia", "South Carolina", "Texas", "water", "transparency",
                 "community"],
        "summary": (
            "This week Amazon withdrew a groundwater permit for its 869-acre King "
            "George County, Virginia campus two days after a newspaper asked about "
            "it, Montgomery County's toughest moratorium challenger backed down "
            "while neighboring Baltimore County moved to extend its own pause "
            "through 2027, and Effingham County, Georgia residents sued over a "
            "zoning ordinance they say cleared the way for OpenAI's data center "
            "behind a signed NDA. Plus: West Virginia certifies a second $12 "
            "billion data center in one county under a law that skips local "
            "review, a South Carolina town moves preemptively, and data centers "
            "become a Texas governor's-race issue."
        ),
        "body": """\
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and what they
mean.

---

### 1. Amazon drops a groundwater permit for its 869-acre Virginia campus, two days after the local paper asked about it

**What happened:** Amazon Web Services withdrew its application to renew a
permit allowing up to 6.4 million gallons a year of groundwater withdrawals
from the Potomac aquifer for its Birchwood Tech Campus, a planned
data-center campus on 869 acres in King George County, Virginia, according
to the [Richmond Times-Dispatch](https://richmond.com/). The withdrawal came
two days after the paper reported on the permit, which Virginia's
Department of Environmental Quality had disclosed through a routine public
notice. The county's own water utility and state Sen. Richard Stuart had
already objected, warning that groundwater levels nearby were already
depleted; Stuart called granting the permit "indefensible" in the
[Fredericksburg Free Press](https://www.fredericksburgfreepress.com/).
Amazon told reporters it would "seek alternate water sources as advised by
VDEQ and Virginia regulation."

**Why it matters:** The permit would not have supplied cooling water — Amazon
says the campus will use closed-loop or air-based cooling — but groundwater
for employee use, landscaping and other site needs. That distinction matters
because it shows the water fight moving past cooling water, the number most
communities ask about first, to every other draw a campus this size puts on
a local aquifer.

**How the notice worked:** Virginia's DEQ, like most state environmental
agencies, is required to publish a public notice before approving a
groundwater withdrawal permit, with a comment period before any decision.
That notice is what let King George's water utility and Sen. Stuart get on
record before a permit was ever granted. Our breakdown of how these water
numbers add up is in
[The Hidden Water Cost of Your AI Prompt](/blog/hidden-water-cost).

*Sources: [Virginia Mercury, Aug 26](https://virginiamercury.com/);
[Maryland Matters, Aug 30](https://marylandmatters.org/);
[Fredericksburg Free Press, Aug 21](https://www.fredericksburgfreepress.com/);
[Potomac Local, Sep 4](https://www.potomaclocal.com/)*

---

### 2. A developer drops its legal fight against Montgomery County's moratorium — because a tougher one already replaced it

**What happened:** Atmosphere Data Centers withdrew its legal appeal of a
six-month data center permitting pause County Executive Marc Elrich ordered
in June, according to [Bethesda Magazine](https://bethesdamagazine.com/) and
[WTOP](https://wtop.com/). The appeal became moot on July 28, when the
Montgomery County Council voted unanimously to pass its own, stronger
18-month moratorium — which superseded Elrich's executive order outright.
Atmosphere had proposed a 360-megawatt, five-building campus at the former
Dickerson power plant site; the company says it is still evaluating its
options for the project.

**Why it matters:** This is a case study in a distinction that matters
anywhere a county executive and a county council can both act: an executive
order is one official's decision and can be reversed by the next official,
or superseded the moment the legislature acts on the same subject. A council
ordinance is a legislative act, harder to undo, and — as this case shows —
strong enough to make a legal challenge to the weaker order pointless before
it was ever decided.

Montgomery County's tracker row and the underlying ordinance are on our
[moratorium tracker](/moratoriums.html) and its
[community page](/communities/montgomery-county-md.html).

*Sources: [Bethesda Magazine, Aug 28](https://bethesdamagazine.com/);
[WTOP, Aug 28](https://wtop.com/);
[The Baltimore Banner, Jul 28](https://www.thebanner.com/);
[Data Center Dynamics, Jul 16](https://www.datacenterdynamics.com/)*

---

### 3. Next door, Baltimore County is moving the opposite direction — toward a longer pause, not a shorter one

**What happened:** Baltimore County's Planning Board held a public hearing
September 3 on a 51-page draft report recommending new data center rules —
limiting them to industrial zones, barring them from agricultural land, and
requiring setbacks from residential property — ahead of a September 17 board
vote on the report, per [The Baltimore Banner](https://www.thebanner.com/).
Separately, five of the county council's seven members back extending the
county's existing moratorium, which is due to expire no later than January
1, 2027, through 2027; County Executive Kathy Klausmeier supports the
extension as well, and the council vote is expected September 21, according
to [WYPR](https://www.wypr.org/). At the hearing itself, residents spoke
overwhelmingly against large data centers, per
[CBS News Baltimore](https://www.cbsnews.com/baltimore/).

**Why it matters:** Baltimore County is using its pause to write specific
rules (a zoning-only restriction, an agricultural-land carve-out, a
residential setback) before the pause lapses and applications resume under
whatever standard existed before.

**What comes next:** The draft rules a planning board produces during a
moratorium usually become the actual standard once the pause ends, whether or
not the council also extends it. Baltimore County's moratorium and its January
2027 expiration are recorded on our
[moratorium tracker](/moratoriums.html) and
[community page](/communities/baltimore-county-md.html).

*Sources: [The Baltimore Banner, Sep 1](https://www.thebanner.com/);
[WYPR, Sep 1](https://www.wypr.org/);
[CBS News Baltimore, Sep 4](https://www.cbsnews.com/baltimore/);
[citybiz, Aug 31](https://www.citybiz.co/)*

---

### 4. West Virginia certifies a second $12 billion data center in one county — under a law that skips local review entirely

**What happened:** Gov. Patrick Morrisey announced that Starwood Digital
Ventures received the state's "high-impact data center" certification for a
$12 billion, roughly 2.16-gigawatt project called Project Tamarack in West
Columbia, Mason County — the sixth large-scale data center now confirmed in
West Virginia, and the second certified in Mason County alone, according to
[West Virginia Public Broadcasting](https://wvpublic.org/) and
[WV MetroNews](https://wvmetronews.com/). The state says Starwood will fund
the project's own infrastructure costs rather than pass them to ratepayers,
and the company says it will use closed-loop cooling to limit water use.
Residents reacted with what one told [WSAZ](https://www.wsaz.com/) was a
"total shocker."

**Why it matters:** West Virginia's certification program, created under
2025's H.B. 2014, lets the state Department of Commerce certify a
"high-impact data center" within 14 days once a developer shows the project
will have a significant economic impact and help attract at least two other
businesses to the state — a state-level approval track that does not run
through the county's own zoning or public-hearing process. [West Virginia
Watch](https://westvirginiawatch.com/) reported in February that the
enabling legislation passed the House without the local-control or
water-protection provisions some lawmakers sought.

**What it means locally:** A state certification is not the same thing as a
local permit, and projects certified under West Virginia's law do not go
through the county's normal zoning or public-hearing process. Mason County's
earlier data-center buyout program for neighboring homeowners, the first of
its kind and profiled in our own reporting, is one arrangement that exists
outside that process.

*Sources: [West Virginia Public Broadcasting, Sep 4](https://wvpublic.org/);
[WV MetroNews, Sep 3](https://wvmetronews.com/);
[WSAZ, Sep 4](https://www.wsaz.com/);
[Herald-Dispatch, Sep 3](https://www.herald-dispatch.com/)*

---

### 5. Georgia residents sue Effingham County, alleging officials signed a secret NDA with OpenAI and skipped a required hearing

**What happened:** Three Effingham County residents filed suit in Effingham
County Superior Court alleging the county commission changed its zoning
ordinance to clear the way for OpenAI's planned "Project Camellia" data
center without holding the two public hearings — one before the planning
board, one before the commission — that state law and the county's own rules
require, according to [The Current](https://thecurrentga.org/) and
[Georgia Public Broadcasting](https://www.gpb.org/). The suit also cites a
non-disclosure agreement County Manager Tim Callanan signed with OpenAI that,
the plaintiffs say, barred him from telling residents about the project — the
same site, near Rincon, where Georgia's Public Service Commission approved a
roughly $20 billion power contract just last week and Sen. Raphael Warnock
called for a statewide moratorium (see our
[coverage](/blog/week-in-review-2026-08-30)). The plaintiffs are asking a
judge to declare the zoning change invalid.

**Why it matters:** This is a different legal tool than a moratorium
lawsuit — it doesn't argue the zoning decision was wrong on the merits, it
argues the county broke its own procedural rules to reach that decision. If
a court agrees, the zoning change itself could be thrown out regardless of
what anyone thinks of the project.

**The legal theory:** Most states require a specific number of public
hearings, at specific bodies, before certain zoning changes take effect, and
those requirements exist independent of whether the ultimate decision was
reasonable. County commission minutes and agendas are public record, and a
missed hearing is often easier to prove than a broader claim that the process
was unfair.

*Sources: [The Current, Sep 3](https://thecurrentga.org/);
[Georgia Public Broadcasting, Sep 3](https://www.gpb.org/);
[WSAV-TV, Sep 3](https://www.wsav.com/);
[Effingham Herald, Sep 3](https://www.effinghamherald.net/)*

---

### 6. A South Carolina town's planning commission recommends a moratorium — even though no large data center has actually applied yet

**What happened:** Mount Pleasant's Planning Commission voted August 31 to
recommend a 120-day moratorium on new data centers to the full town council,
which takes it up September 8, according to
[Live 5 News](https://www.live5news.com/) and
[The Post and Courier](https://www.postandcourier.com/). Mayor Will Haynie
told the paper there is "no immediate rush" — no developer has yet proposed
a large-scale data center east of the Cooper River — but the pause is meant
to give staff time to write a clearer definition of what counts as a "data
center" before one is proposed, so that small business server rooms aren't
swept up by rules meant for hyperscale campuses.

**Why it matters:** Most moratoriums in this tracker respond to a specific
project already in the pipeline. Mount Pleasant's is preemptive — written
before any application exists, specifically so the definition and the rules
are settled before a developer, not after.

**The legal angle:** Courts have been more skeptical of moratoriums that look
like they were written to stop a single, named, already-filed project. That
pattern is what's being litigated in a Michigan lawsuit we covered two weeks
ago. A pause adopted for a stated planning purpose, before any specific
application exists, is the more legally durable version of the same tool.

*Sources: [Live 5 News, Aug 31](https://www.live5news.com/);
[The Post and Courier, Aug 31](https://www.postandcourier.com/);
[ABC News 4, Aug 31](https://abcnews4.com/);
[WCBD News 2, Aug 31](https://www.counton2.com/)*

---

### 7. Data centers become a Texas governor's race issue as a Democratic candidate calls for a special legislative session

**What happened:** Democratic gubernatorial candidate Gina Hinojosa held a
campaign stop outside the El Paso County Courthouse on August 31 calling on
Gov. Greg Abbott to convene a special legislative session on data centers,
according to [El Paso Matters](https://elpasomatters.org/) and
[KVIA](https://kvia.com/). Hinojosa said that, if elected, she would seek to
ban non-disclosure agreements between developers and local officials,
prohibit local tax subsidies for data centers, require union labor, and void
water contracts if local supplies face shortages. The stop came as Meta
builds a $14 billion data center campus in El Paso.

**Why it matters:** A campaign promise is not a policy, and a special
session requires the governor to call one — Hinojosa cannot do that unless
she wins. What it signals is that data centers, water and electricity costs
have moved from a local zoning fight into a statewide campaign issue that a
candidate expects to help, not hurt, a run for governor.

**What comes next:** A candidate's platform is not enforceable until it
becomes a bill that passes and is signed. Texas's 2027 legislative session,
not the campaign trail, is where any of this would actually happen. Officials'
on-the-record positions are tracked on our
[officials scorecard](/scorecard.html).

*Sources: [El Paso Matters, Aug 31](https://elpasomatters.org/);
[KVIA, Aug 31](https://kvia.com/);
[KTSM, Aug 31](https://www.ktsm.com/);
[CBS Austin, Aug 31](https://cbsaustin.com/)*

---

### What to watch next week

- **Baltimore County, MD** — whether the Planning Board's September 17 vote
  on its draft rules, and the council's September 21 extension vote, land as
  expected
- **Mount Pleasant, SC** — whether the full town council adopts the
  120-day moratorium its Planning Commission recommended
- **Effingham County, GA** — the county's response to the residents' lawsuit
  over the zoning ordinance and the OpenAI non-disclosure agreement
- **King George County, VA** — whether Amazon returns with an alternate water
  source for the Birchwood campus, and what that source turns out to be
- **Mason County, WV** — whether Starwood's Project Tamarack files for any
  local permits now that it holds state certification

---

*Every Sunday we cover the week's most important data center stories and
explain the underlying concepts. Know a story we should cover? Reach out at
hello@aigridwatch.com or sign up for the newsletter below.*
""",
    },
    {
        "id": "virginia-september-2026-decision-calendar",
        "art": "moratorium",
        "section": "stories",
        "title": "Virginia Has Three Data Center Votes in the Next Five Weeks. Here Is What Each One Can and Cannot Do.",
        "seo_title": "Virginia data centers: Loudoun, Fairfax and Richmond votes, Sept–Oct 2026",
        "date": _dt.date(2026, 9, 5),
        "author": "GridWatch AI",
        "tags": ["Virginia", "Loudoun County", "Fairfax County", "moratoriums", "Dominion Energy", "rate cases"],
        "summary": "Loudoun votes on pause options September 15 and on 23 grandfathered projects October 6; Fairfax's Planning Commission hears the Plaza 500 substation September 24. Behind them sits a governor who has said no to a statewide pause, a rate class that makes 25 MW customers pay for the grid they reserve, and a Dillon's Rule that limits what any county can actually stop.",
        "body": """
Virginia has more data centers than any other state, and for most of the last
decade the fights over them stayed local. That changed this summer.
Between July 22 and September 1, the state's largest data center county voted
to draft a pause, its most populous county set a hearing on a substation that
a congressman has asked it to deny, two more counties asked the governor for a
statewide moratorium, and the governor's office said no. Three of the votes
that follow from all this land in the next five weeks.

This post is the calendar, with one caveat repeated throughout: in Virginia a
"moratorium" is a word the county attorney will correct, and the legal
difference matters.

## September 15 — Loudoun County: pause options

On July 22 the Loudoun County Board of Supervisors passed Supervisor Juli
Briskman's motion, 6-1-2, directing the county attorney to return in
September with options for pausing new data center applications while the
county finishes its data center standards, per [Loudoun
Now](https://www.loudounnow.com/news/loudoun-supervisors-eye-data-centers-moratorium-more-regulations/article_63c90942-647a-4af6-9d43-5ae05a148153.html).
Supervisor Kristen Umstattd voted no; Supervisors Kershner and Letourneau were
absent.

The same report carries the limit. County Attorney Leo Rogers told the board
it is not legal for the county to enact a moratorium on data centers. What it
can do, he said, is "pause" legislative applications — rezonings and special
exceptions, the ones that need a board vote — for up to a year. Administrative
applications, such as site plans on land already zoned for the use, cannot be
paused, because state code sets the review clock.

That distinction is the whole story of Amazon's newest Ashburn filing. In
March Amazon Data Services bought George Washington University's Ashburn
campus for $427 million, and county economic development director Buddy Rizer
told [WTOP](https://wtop.com/loudoun-county/2026/03/loudoun-county-will-fight-to-keep-amazon-data-center-off-just-sold-gw-campus-in-ashburn/)
that "at no time has the Board of Supervisors envisioned data centers on that
property." In late July Amazon filed a site plan for four data center
buildings on the 122-acre campus, per [Northern Virginia
Magazine](https://northernvirginiamag.com/news/2026/07/31/amazon-plans-4-data-centers-on-george-washington-universitys-loudoun-campus/).
At an August meeting the company presented the plan, called Bridgefield Tech
Center, as roughly 800,000 square feet, and residents and Briskman told
[WTOP](https://wtop.com/loudoun-county/2026/08/concrete-jungle-as-amazon-details-plans-for-new-ashburn-data-centers-some-residents-are-fed-up/)
the application relies on 1972-era zoning to proceed as a site plan, with no
Planning Commission review, no public hearing and no board vote. If that
reading holds, it is exactly the kind of application a Loudoun pause could not
touch. Whether it holds is the fight; the county says the site is not
by-right. The dossier is
[here](/projects.html#amazon-bridgefield-ashburn-va).

## October 6 — Loudoun County: the 23 grandfathered projects

There is a second Loudoun item, and it is easy to confuse with the first. Last
year the board required new data centers to go through its updated rules and
a public hearing, but 23 projects already in development and not yet built
were exempted. Briskman and Supervisor Laura TeKrony want those 23 put through
the same regulations, hearings and a final board vote. On September 1 the
board delayed that vote and asked the county attorney to review the proposal
to avoid lawsuits, according to [FOX 5](https://www.fox5dc.com/news/vote-delayed-proposal-halt-loudoun-county-data-center-projects).
It returns October 6.

The two items are distinct. The September 15 vote is about applications that
have not been filed. The October 6 vote is about 23 that were approved under
the old rules.

## September 24 — Fairfax County: the Plaza 500 substation

Fairfax rewrote its data center zoning two years ago. The ordinance amendment
adopted September 10, 2024, per the [county's own
release](https://www.fairfaxcounty.gov/news/board-supervisors-approve-new-data-center-zoning-ordinance-amendment),
requires 200 feet between a data center building and an adjacent residential
lot line, 300 feet for backup generators, a mile from any Metro station, full
enclosure or screening of mechanical equipment, and noise studies before and
after construction. A companion amendment for electrical substations, adopted
in December 2025, sets a 100-foot residential setback, a 12-foot solid wall
and a 55 dBA nighttime limit at residential property lines, per the [county's
release](https://www.fairfaxcounty.gov/news/board-supervisors-approves-electrical-substation-zoning-amendment)
— while leaving substations by-right in industrial zones.

Which is why the Plaza 500 fight in Lincolnia runs through a 2232 public
facility review rather than a rezoning. Starwood Capital's data center campus
is by-right under its industrial zoning; the substation Dominion Energy needs
to power it is the only piece with a public process. Rep. Don Beyer wrote to
the Planning Commission on July 30 asking it to deny the substation permit,
saying data center infrastructure "should not be built in residential areas
where its scale and likely impacts are fundamentally incompatible with the
character and quality of life of adjacent neighborhoods," per [his
office](https://beyer.house.gov/news/documentsingle.aspx?DocumentID=9183).
The Planning Commission's review is scheduled for September 24 at 7 p.m.; the
[dossier](/projects.html#plaza-500-lincolnia-va) has the full timeline back
to the 2024 SCC transmission case, and the county's governing body is on the
[Fairfax community page](/communities/fairfax-county-va.html).

## The ask that Richmond turned down

On July 30, state Sen. Glen Sturtevant wrote to Gov. Abigail Spanberger asking
her to use executive authority for an immediate moratorium on new data center
approvals while the state assesses its grid, water and infrastructure, per
[Virginia Lawyers Weekly](https://valawyersweekly.com/2026/08/13/spanberger-rejects-data-center-moratorium-virginia-growth/).
Sens. Richard Stuart and Russet Perry separately asked for a special session
on groundwater, per [NBC4](https://www.nbcwashington.com/news/local/northern-virginia/virginia-state-senators-call-for-data-center-moratorium/4137267/).
Two county boards joined them: Spotsylvania adopted a resolution 4-2 on
August 11 backing Sturtevant's request, per
[WJLA](https://wjla.com/news/local/spotsylvania-county-backs-call-for-statewide-moratorium-on-data-centers-abigail-spanberger-ai-energy-use-zoning-decisions),
and on September 1 Stafford's board directed staff to draft letters asking for
a special session and, failing quick legislation, a temporary pause on new
large-scale approvals, per [Potomac
Local](https://www.potomaclocal.com/2026/09/04/stafford-supervisors-seek-state-and-federal-data-center-limits/).

The governor's office answered on August 11. Its statement to The
Progress-Index, as reported by Virginia Lawyers Weekly, said the
administration's regulatory approach "supersedes any effort to block them
from being developed," pointing to the new consumption tax and an SCC
directive on transmission costs. No pause. The site's [state
row](/states/virginia.html#s-pushback-already-happening-in-virginia) records it as
rejected.

## What the state did instead

The state took two other steps.

First, the rate class. On November 25, 2025 the State Corporation Commission
issued its final order in Dominion's biennial review, case PUR-2025-00058,
creating rate class GS-5 for customers demanding 25 megawatts or more,
effective January 1, 2027. Per the [SCC's
release](https://www.scc.virginia.gov/about-the-scc/newsreleases/release/scc-issues-order-on-dev-biennial-review-2025/scc-rules-in-dev-biennial-review-case.html),
those customers must pay minimum demand charges covering at least 85% of
their contracted transmission and distribution demand and 60% of generation
demand — the point being that a campus that reserves capacity and never uses
it still pays for the wires built for it. The same order cut Dominion's rate
request: residential bills rise $11.24 a month in 2026, 23.7% less than the
utility asked for.

Second, the legislature. Of 61 data center bills filed in the 2026 session,
15 reached the governor, per
[MultiState](https://www.multistate.us/insider/2026/3/30/virginia-lawmakers-pass-15-data-center-bills-as-tax-exemption-fight-looms).
They include HB 153, a permit process for facilities of 100 MW or more with
sound assessments within 500 feet of homes and schools and locality
assessments of water, agriculture and historic resources; SB 553, which
requires annual water consumption estimates in rezoning and permit decisions;
and HB 1393, directing Dominion to petition the SCC for rates that recover new
generating-capacity costs from 25 MW customers. The governor's July 6 release
says she signed the generator, local-assessment and ratepayer measures, but it
names no bill numbers, so the release alone does not confirm each bill's final
status.

## See also

- [Virginia state page](/states/virginia.html) — every tracked project,
  pause, governing body and race in the state
- [Moratorium tracker](/moratoriums.html) — 14 Virginia rows, each with its
  source and derived status
- [Senators](/senators.html) — Sen. Warner's Power for the People Act, which
  would push the GS-5 idea nationwide
""",
    },
    {
        "id": "nc-august-moratorium-wave-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "North Carolina Added Eight Data Center Pauses in August. Read the Fine Print Before You Cite One.",
        "seo_title": "North Carolina data center moratoriums: August 2026's eight votes",
        "date": _dt.date(2026, 9, 5),
        "author": "GridWatch AI",
        "tags": ["North Carolina", "moratoriums", "local government", "zoning"],
        "summary": ("Eight North Carolina councils and county boards paused data centers in"
                   " August, or extended a pause that was about to lapse. The terms range "
                   "from six months to two years, and half of them carry a size threshold "
                   "or a geographic carve-out that changes what they cover."),
        "body": """
North Carolina's data center pauses came in a cluster last month. Between
August 3 and August 25, five county boards and three city councils either
enacted a moratorium or extended one that was days from expiring. The [North
State Journal](https://nsjonline.com/article/2026/09/data-center-moratorium-count-rises-again/),
which has been keeping a running count from public records, put the statewide
total at **at least 14 counties and 20 municipalities** by early September, up
from [11 and 17](https://nsjonline.com/article/2026/08/data-center-moratoriums-spreading/)
a month earlier. Our own [tracker](/moratoriums.html) lists 28 pauses in
force in the state as of this post, each with its source and end date.

The headline number says little about these votes. What matters is *what each
one actually covers*, because the eight are not alike. Four have a size
threshold. Two
apply only outside town limits. Three end early if the jurisdiction adopts new
rules. One of them was extended for twice as long as the agenda proposed, and
another was lengthened after residents asked for something far longer.

## The eight, in the order they happened

**Edgecombe County, August 3 — two years.** After a public hearing, all five
commissioners present voted for a moratorium under which, until August 3,
2028, the county "cannot accept, process and approve development applications
and development permits for data centers and related uses within the county's
zoning jurisdiction," per the [Rocky Mount Telegram / Daily
Reflector](https://www.reflector.com/apgstate/commissioners-approve-two-year-moratorium-on-data-centers/article_d746111c-f601-5252-9055-22af0e2b292e.html).
The same report says the vote followed news that Energy Storage Solutions,
which had been eyeing a wooded parcel in the Kingsboro Business Park, had
backed out. Two years is the longest term in this group.
[Community page](/communities/edgecombe-county-nc.html).

**Waxhaw, August 11 — twelve months.** The town board voted unanimously to
pause "acceptance, processing and approval of development applications for
data centers, cryptocurrency mining facilities, data storage and processing,
and related telecommunications equipment," according to
[WBTV](https://www.wbtv.com/2026/08/13/town-waxhaw-unanimously-approved-12-month-moratorium-data-centers/).
No proposal was pending. The mayor's stated reason was to avoid getting
"caught unprepared." [Community page](/communities/waxhaw-nc.html).

**Alamance County, August 17 — one year, 10 MW threshold.** Commissioners
voted 5-0 after a hearing that ran more than two hours, with more than 23
speakers in favor, per [Elon News
Network](https://www.elonnewsnetwork.com/article/2026/08/alamance-county-commissioners-pass-one-year-data-center-moratorium).
The ordinance applies to "large-scale" projects, which the county defines as
needing 10 megawatts or more, and it requires the board to meet at least 30
days before the August 2027 expiry to decide whether to let it lapse or extend
it. Commissioner Ed Priola said non-disclosure agreements "should be not part
of government."
[Community page](/communities/alamance-county-nc.html).

**Yadkin County, August 17 — two years, unincorporated areas only.** The
agenda carried a 12-month pause. After more than an hour of opposition
testimony, a commissioner moved to double it, and the board approved two years
5-0, according to the [Yadkin
Ripple](https://www.yadkinripple.com/news/moratorium-approved-for-yadkin-county-as-potential-yadkinville-data-center-project-announced/article_485d48fb-c61b-4167-b885-3d469e9a6bbe.html).
The same story reports the catch: the moratorium covers unincorporated county
land only, and the county manager confirmed it does not reach the
municipalities. That matters because the Ripple also reports that Enovum Data
Centers, operating as White Fiber, has announced a $60 million purchase of two
former Unifi properties *inside Yadkinville* for campuses it says would start
at 60 MW with potential for about 200 MW. The county's pause does not touch
that site. [Community page](/communities/yadkin-county-nc.html).

**Greensboro, August 18 — 180 days, 10 MW threshold.** Council voted 8-0 with
one recusal for a pause on data centers whose electrical demand exceeds 10
megawatts, per the [Greensboro
Thread](https://greensborothread.com/news/politics/greensboro-nc-data-center-moratorium-denise-roth/).
The draft council had [voted on August 3 to take to a
hearing](https://www.wfdd.org/politics-government/2026-08-04/greensboro-randolph-officials-take-steps-to-address-data-centers)
was 120 days; council lengthened it after public input, and residents in the
room were asking for 32 months. The
[North State Journal](https://nsjonline.com/article/2026/09/data-center-moratorium-count-rises-again/)
puts the end in mid-February 2027. [Community page](/communities/greensboro-nc.html).

**Durham County, August 24 — nine months, 100,000 sq ft threshold, with an
exemption.** The county's own [manager's
update](https://dconc.gov/DurhamCo-News/From-the-Desk-to-the-County-Manager-August-28-2026.htm)
describes a moratorium on "the creation of new data centers and the expansion
of current data centers, beyond 100,000 total square feet," with a staff draft
ordinance due in December and adoption targeted for May.
[WFAE](https://www.wfae.org/2026-08-26/durham-county-data-center-moratorium)
reports the vote was 4-1, that it runs to May 2027 in step with the City of
Durham's separate pause, and that the lone no vote, Commissioner Nida Allam,
objected to the exemption: facilities under 100,000 square feet that use
closed-loop cooling and have no diesel backup generators are not covered.
[Community page](/communities/durham-county-nc.html).

**Kings Mountain, August 25 — extended twelve months.** The city's original
182-day pause, adopted in February, was set to lapse the same week. The
[August 25 agenda](https://www.cityofkm.com/AgendaCenter/ViewFile/Agenda/_08252026-984)
gave council two ordinances to choose from, a 12-month extension and a 6-month
one. Per the [North State
Journal](https://nsjonline.com/article/2026/09/data-center-moratorium-count-rises-again/),
council took the year. [Community page](/communities/kings-mountain-nc.html).

**Whiteville, August 25 — twelve months, with an early-end clause.** The city
council enacted an immediate pause on new data centers, data processing
facilities and cryptocurrency mining, running to August 25, 2027 "or until the
city adopts a zoning ordinance text amendment addressing these land uses,
whichever comes first," per
[WECT](https://www.wect.com/2026/08/26/whiteville-approves-12-month-moratorium-new-data-centers-crypto-mining/).
The stated concerns were water for cooling, electricity demand, diesel backup
emissions and noise, and the fact that the city's code had no definition for
any of it. [Community page](/communities/whiteville-nc.html).

## What the fine print has in common

**Thresholds cut both ways.** Alamance and Greensboro draw the line at 10 MW;
Durham County at 100,000 square feet. A threshold keeps a pause from sweeping
in a hospital's server room, which is why counsel likes it. It also means a
developer can size a first phase to slip under it.

**"County" often means "unincorporated."** Yadkin's board said so on the
record. Durham County and the City of Durham have two separate moratoriums
with two separate end dates. A county pause may not apply inside town limits
at all.

**The clock has escape hatches.** Whiteville's pause ends the day the city
adopts a text amendment. Alamance requires a decision meeting 30 days before
expiry. Kings Mountain shows the other direction: a "six-month" pause adopted
in February now runs eighteen months. Our tracker derives each row's status from its stated end
date, so a lapsed pause shows as *Expired* rather than staying "Enacted"
forever.

**Length can change at the meeting.** Yadkin doubled its term after an hour of
comment. Greensboro added two months. Neither board arrived intending to do
that.

## What this does not tell you

A moratorium is a pause, not a policy. Every one of the eight is explicitly a
window for staff to write rules, and the rules are where the substance will be:
setbacks, noise limits, water sourcing, who pays for grid upgrades. Several of
these jurisdictions have said drafts are due this winter. That is the meeting
to watch.

## See also

- [North Carolina state page](/states/north-carolina.html) — every tracked
  locality, project and pause in the state, with sources
- [Moratorium tracker](/moratoriums.html) — all 397 rows nationwide, with
  end dates and verification status
""",
    },
    # ── New Jersey's ban wave, and the trouble with counting it ──
    {
        "id": "new-jersey-ban-count-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "Four Groups Counted New Jersey's Data Center Bans. They Got 37, 38, 50 and 69.",
        "seo_title": "New Jersey data center bans: why four counts disagree",
        "date": _dt.date(2026, 9, 2),
        "author": "GridWatch AI",
        "tags": ["New Jersey", "moratoriums", "bans", "ordinances",
                 "Millville", "Vineland", "Monroe Township", "Andover",
                 "Stafford Township", "East Brunswick", "litigation",
                 "Data Center Fair Share Act", "analysis"],
        "summary": (
            "Three New Jersey towns banned data centers on the same night in late "
            "August. Four organizations published a statewide count in the same two"
            " weeks and got four different numbers, because they are counting "
            "different things. Here is why the discrepancy matters more than any of"
            " the four totals."
        ),
        "body": """
Three New Jersey towns banned data centers on the same night in late August.
That is now an ordinary week here. It raises a basic question: how many towns
have done this?

Four organizations published a count in the last two weeks of August. They got
37, 38, "more than 50," and 69.

None of them is wrong, exactly. They are counting different things, and the
reasons they differ say more than any of the four numbers.

## The four counts

- **38.** The Climate Revolution Action Network's tally, reported by
  [94.3 The Point on August 27](https://943thepoint.com/ixp/385/p/data-center-bans-sweep-new-jersey/),
  which made Jackson "the 38th New Jersey community" to act.
- **~38.** [datacenterbans.com](https://www.datacenterbans.com/), a national
  tracker built by Will Manidis and last updated August 28, counts "roughly 38
  municipalities that have blocked data centers by local ordinance, the most of
  any state."
- **More than 50.** Charlie Kratovil of Food and Water Watch, quoted by
  [Patch](https://patch.com/new-jersey/eastbrunswick/data-centers-banned-east-brunswick-environmental-group-applauds-move)
  the night East Brunswick acted: "East Brunswick now joins more than 50 other
  New Jersey communities in taking this action."
- **69.** The Pinelands Preservation Alliance's
  [tracker](https://pinelandsalliance.org/datacenters/): "As of August 27,
  2026, the following 69 New Jersey municipalities have banned data centers."

Our own [moratorium tracker](/moratoriums.html) carries 67 New Jersey
localities — 62 recorded as enacted, five as proposed. That is the most of any
state; nationally we have 317 enacted rows across 37 states.

We should be equally honest about the soft part of our own number. Forty of
those 67 New Jersey rows are sourced to the Pinelands list itself, with no
ordinance number and no adoption date we have read. They carry the date we read
the list, not the date the town acted. That is a weaker claim than our rows for
Stafford or East Brunswick, and the tracker marks them as such.

## Why the counts diverge

Three reasons.

**A ban, a moratorium and a zoning amendment are not the same instrument.**
Stafford Township's Ordinance 2026-22, [reported by
Patch](https://patch.com/new-jersey/barnegat-manahawkin/data-center-ban-approved-stafford-township),
says it plainly: "All data centers are hereby prohibited from operating
anywhere in the Township of Stafford." East Brunswick's Ordinance 26-21 does
something narrower — Patch reported it defines data centers and makes them a
prohibited use in all commercial, business and industrial zoning districts.
Both get counted as bans. Only one is a blanket prohibition on its face, and
the difference is exactly where an application in a district nobody listed
would go.

**Introduced is not adopted.** Jersey City introduced a ban in July; our
tracker still carries it as proposed, along with Howell, Andover, North
Plainfield and Plainfield. A count that includes introductions runs ahead of a
count that waits for second reading. The Inquirer
[reported in early August](https://www.inquirer.com/south-jersey/monroe-township-data-center-lawsuit-ban-collingswood-20260805.html)
that Collingswood had a data center ban headed for final passage in early
September. We have not confirmed the outcome, so we are not counting it.

**Documentation costs time.** The largest count is also the one with the least
per-town paperwork: most entries on the Pinelands list carry no ordinance
number. That is not a knock on a tracker doing more than anyone else in the
state. It does mean the number is harder to verify town by town.

## What a ban actually stops

Three New Jersey cases, in increasing order of how much the ban accomplished.

**Vineland: the wave arrived after the vote.** On August 18 the Vineland
planning board approved the site plan for the second phase of a 300 MW campus
being built by DataOne for Nebius, whose capacity there is tied to a Microsoft
deal [WHYY](https://whyy.org/articles/vineland-planning-board-approves-data-center-plan/)
described as worth 17 billion dollars. WHYY reported a six-hour hearing
attended by a couple hundred people, that nobody spoke in favor during public
comment, and that the 8–1 approval drew boos from the room. Phase one was
already under construction. A citywide ban passed this month would not touch
any of it. See our [Vineland briefing](/communities/vineland-nj.html).

**Millville: a ban against a proposal never formally filed.** The Board of
Commissioners banned data centers citywide on May 19, which
[News 12](https://newjersey.news12.com/2026/05/20/millville-bans-data-centers-killing-largest-proposed-facility-in-new-jersey-history/77eDMHsKNvb6HkPeGLzLLN)
reported killed the A1 Data Center, describing it as a 2.6 million square foot
facility that would have drawn 1.4 GW at full capacity. The developer's own
[master plan page](https://www.a1datacenter.net/master-plan-development)
advertises the site at 1300 Wheaton Avenue as a "66-acre master-planned
development" with "2.9M SQ FT of optimized technical space," a "1.4 GW" scale
horizon, "49 MW Live redundant substation energy" today, and a five-acre
freshwater cooling pond. The two square-footage figures do not match: 2.6
million from the newsroom, 2.9 million from the developer. Our project dossier
records that no site plan was ever formally submitted to the city, so on the
public record the project the ban is credited with stopping was still a
marketing page. See our
[Millville briefing](/communities/millville-nj.html).

**Monroe Township and Andover: banned, then sued.** Monroe adopted a
township-wide ban on April 22 that reached previously approved projects. On
June 5, Hexa Builders filed a 104-page, 20-count complaint in Gloucester County
Superior Court seeking 300 million dollars, later removed to federal court in
Camden. Among the counts is a First Amendment theory: per the
[Jersey Vindicator's](https://jerseyvindicator.org/2026/08/01/developer-challenges-gloucester-county-data-center-ban-on-free-speech-grounds)
reading of the filing, Hexa argues data centers are used "in sending email and
text messages, using social media, storing data to be retrieved from
internet-based searches," so restricting them burdens speech. Monroe's
attorney, Todd Gelfand, moved to dismiss on July 28, arguing the ban is
ordinary land-use regulation and that a township has a right to amend zoning in
response to public objection; the Inquirer reported that U.S. District Judge
Edward Kiel had not ruled as of early August. Andover Township drew a separate
suit on July 10, when National Land Developers — which holds 248 Stickles Pond
Road — asked the Sussex County court to void Ordinance 2026-13, alleging
defective notice and an arbitrary Land Use Board review.
[WRNJ](https://wrnjradio.com/developer-files-lawsuit-challenging-andover-township-data-center-ordinance/)
reported township officials said they intend to defend and have no interest in
settling.

Neither suit has produced a ruling. For a town with a live application, a ban
has so far been the start of litigation rather than the end of the dispute.

## The state layer

Municipal bans are not New Jersey's only lever. On July 7, Gov. Sherrill signed
the Data Center Fair Share Act (S731/A796), which
[the governor's office](https://www.nj.gov/governor/news/2026/20260707a.shtml)
describes as creating "a new ratepayer class and rate structure for data
centers, ensuring they pay for their own energy use and associated grid
infrastructure," and requiring large loads to "cut back before residential
ratepayers are impacted" when the grid is strained.

## See also

- [New Jersey state page](/states/new-jersey.html) — every tracked locality,
  project and ban in the state
- [Moratorium tracker](/moratoriums.html) — 317 enacted rows across 37 states,
  each with its own source and read date
- [Project tracker](/projects.html) — the Vineland, Millville, Monroe and
  Andover dossiers, with the permit paper trail for each
""",
    },
    # ── The gas buildout, the water behind it, and the notice being deleted ──
    {
        "id": "gas-buildout-water-notice-2026",
        "art": "oversight",
        "section": "stories",
        "title": "The Power Plant Is Now Part of the Data Center \u2014 and the Public Notice for It Is Being Deleted",
        "seo_title": "Data center gas plants and the vanishing public notice",
        "date": _dt.date(2026, 8, 26),
        "author": "GridWatch AI",
        "tags": ["natural gas", "Global Energy Monitor", "air permits",
                 "New Source Review", "EPA", "water", "Ceres", "Ohio",
                 "Pike County", "OpenAI", "SB Energy", "Texas", "analysis"],
        "summary": (
            "Three things landed in the same week. Global Energy Monitor "
            "counted 189 GW of U.S. gas capacity in development tied to data "
            "centers \u2014 nearly double the figure six months earlier. Ceres "
            "put a number on the water those power plants use, which is the "
            "part of a data center's water footprint nobody meters. And EPA "
            "moved to delete the federal requirement that states give public "
            "notice on the air permits those plants need. Read together, they "
            "describe one shift: the generator is now part of the project, "
            "and the process for the generator is the process being narrowed."
        ),
        "body": """\
Three separate items landed in the last week of August 2026. Individually
each is a news story. Together they describe a single structural change in
how these projects get built \u2014 and where a community still has a say.

**One.** Global Energy Monitor counted **189 GW of U.S. gas-fired capacity in
development tied specifically to data centers**, up from 97 GW at the end of
2025 \u2014 nearly a doubling in six months
([GEM, Aug 25](https://globalenergymonitor.org/research/us-gas-power-proposals-tied-data-centers-nearly-double-six-months)).

**Two.** Ceres modeled the water consumed by the power plants that serve data
centers in the seven states holding about half the country's fleet, and put
it at roughly **3.4 trillion gallons of freshwater a year** \u2014 a figure that
dwarfs on-site cooling, which is the only number most hearings ever discuss
([Ceres, Aug 25](https://www.ceres.org/resources/reports/water-behind-the-watts-the-hidden-risk-of-powering-data-centers)).

**Three.** EPA moved to eliminate the federal requirement that states
publicize and take comment on minor-source air permits \u2014 the permit class
that covers many data centers and the generation built alongside them
([New York Times, Aug 25](https://www.nytimes.com/2026/08/25/climate/epa-data-centers-public-comment.html)).

The through-line: for a growing share of projects, the power plant is no
longer something the utility builds somewhere else. It is on the parcel, in
the same application, owned by the same parties. That moves the decision out
of the rate case and into the air permit \u2014 which is the exact process now
losing its public-notice floor.

---

### Part 1 \u2014 The gas number, and its honest caveats

GEM's Global Oil and Gas Plant Tracker now counts 378 GW of U.S. gas capacity
across the announced, pre-construction, and construction phases, up from
252 GW at the end of 2025 \u2014 a 50% increase in six months. Of that, **189 GW
is tied to data centers.** U.S. gas capacity actually *under construction*
reached 52 GW, against China's 24 GW; on the full development pipeline, the
U.S. now leads roughly three to one.

Texas alone accounts for 122 GW in development \u2014 31% of the national total,
up 51% in six months \u2014 with 77 GW of that designated for data centers.

Now the caveats, which matter more than the headline:

- **About 86% of the U.S. pipeline is announced or pre-construction**, not
  under construction. An announcement is a press release, not a turbine.
- **Nearly a quarter of the data-center-linked gas projects have no named
  start year at all.**
- **Two-thirds of global gas capacity in development has no identified
  turbine manufacturer**, and turbine lead times now run years. GEM logged
  45 GW of announced and pre-construction capacity slipping in the first half
  of 2026 alone.

GEM's own project manager, Jenny Martos, framed the tracker's limits plainly:
this wave of proposals is "running headlong into the hurdles of an already
tight gas market."

The caveats cut both ways. On-site generation presented as settled may still
be at the announcement stage, without a named turbine supplier or a
contracted delivery date. The 189 GW total, likewise, is a development
pipeline, not poured concrete. **For any single project, the phase matters
more than the total.**

### Part 2 \u2014 Pike County is the template, not the exception

The clearest example of the new structure is the PORTS-Pike Technology
Campus in Piketon, Ohio \u2014 already tracked in our
[project dossiers](/projects.html).

The shape of the deal:

- **8 GW-IT of capacity leased by OpenAI** from SB Energy, a SoftBank Group
  company, under a 20-year lease
  ([OpenAI, Aug 18](https://openai.com/index/openai-joins-ports-pike-project/)).
- **9.2 GW of new on-site natural gas generation**, funded in part through
  $33.3 billion tied to the U.S.\u2013Japan Strategic Trade and Investment
  Agreement. **The generating assets are to be owned by the U.S.
  government**, with SB Energy operating them.
- **The land is federal** \u2014 DOE's former Portsmouth Gaseous Diffusion
  Plant, a uranium enrichment site with its own long contamination record.
- **The financing is circular.** OpenAI invested $500 million in SB Energy in
  January 2026; Nvidia announced a $1.5 billion investment this month and is
  the campus's compute provider. The tenant and the chip supplier are both
  investors in the landlord.

If that were a utility-built plant, there would be a rate case, a docket
number, and a ratepayer-impact figure a commissioner has to look at. Here,
much of that is displaced. We made the same point about Amazon's
[7.65 GW gas plant in Pecos County](/blog/amazon-pecos-county-gas-plant-2026.html):
when the generation is behind the meter, the ratepayer argument thins out
and the leverage moves to the air permit and the local land-use process.

Two public processes still apply at Piketon, and both apply to similar
projects elsewhere:

- **The transmission still gets sited publicly.** AEP Ohio's roughly 50-mile,
  765 kV Piketon Area Improvements Project runs through Pike, Jackson, and
  Gallia counties and goes to the **Ohio Power Siting Board** \u2014 a
  contested proceeding with intervenor rights, regardless of who owns the
  gas plant.
- **The air permit still exists.** Behind-the-meter generation is still a
  stationary source. Which brings us to the third item.

### Part 3 \u2014 The water nobody meters

Ceres' *Water Behind the Watts* looked at Virginia, Texas, California,
Illinois, Georgia, Ohio, and Arizona \u2014 about half the U.S. data center
fleet \u2014 and found:

- Roughly **3.4 trillion gallons of freshwater a year** associated with the
  electricity those data centers use, which Ceres compares to about **12
  times** the combined annual use of Los Angeles, Phoenix, and Washington,
  D.C.
- **78%** of electricity in those states comes from plants that need water to
  operate.
- **66%** of those water-using plants sit in areas rated medium-high to
  extremely high water stress.
- By 2030, the associated annual withdrawals could reach **4.1 to 7.6
  trillion gallons.**

One precision note: **withdrawal and consumption are not the same number.**
A once-through cooled plant withdraws enormous volumes and returns most of
it (warmer); a cooling-tower plant withdraws less and evaporates most of what
it takes. Coverage of this report uses both words, and company water figures
do not always say which metric they report or whether they cover generation
or only the building.

On disclosure, the gap is stark. **Meta is the only hyperscaler that reports
indirect water embedded in purchased electricity, and its 2024 figure was
more than 20 times its direct data-center water consumption** \u2014 rising every
year since 2021. Amazon told Latitude Media it tracks the number but has not
published it, citing the absence of a reporting standard. Neither Google nor
Microsoft said whether they track it at all
([Latitude Media, Aug 26](https://www.latitudemedia.com/news/data-centers-hidden-water-footprint-is-linked-to-the-grid/)).

So when a project promises a closed-loop cooling system and a modest gallons-
per-day figure, that promise is real, and it describes the small half of the
footprint. **The other half depends on where the facility's power comes from,
and how much water *that* plant uses.**

### Part 4 \u2014 The door that is closing

On July 1, 2026, EPA proposed removing the **minimum federal public
participation requirements for minor New Source Review permitting** in state
implementation plans; it published in the Federal Register on July 7, and the
comment period closed **August 21, 2026**
([EPA news release](https://www.epa.gov/newsreleases/epa-proposes-streamline-state-and-local-permitting-process-minor-sources);
[Federal Register, Jul 7](https://www.federalregister.gov/documents/2026/07/07/2026-13667/minor-new-source-review-program-air-permitting-public-participation-requirements-for-state)).

Minor NSR is the permit class that covers new minor stationary sources and
minor modifications to existing ones \u2014 in practice, many data centers, their
backup generator fleets, and emissions-increasing additions at existing
power plants. It is the process where a resident first learns a facility is
coming.

EPA's framing is that it is returning a procedural choice to the states.
Administrator Lee Zeldin: state and local authorities "closest to issues
should make permitting decisions, not Washington." The agency says emission
standards themselves are unchanged.

That framing is worth taking literally, because it defines where the fight
now is. **The proposal does not forbid public notice. It removes the federal
floor requiring it.** Every state keeps the authority to require notice and
comment in its own minor NSR program \u2014 and after this rule, that becomes a
state-by-state decision made by each state's air agency, not a national
guarantee.

Roughly 200 environmental, health, and community organizations, plus more
than a dozen states, filed in opposition during the comment window
([NYT, Aug 25](https://www.nytimes.com/2026/08/25/climate/epa-data-centers-public-comment.html)).
That window is now shut. What is not shut is the state one.

Meanwhile the generation rules are moving the same direction: CEOs of
generation-and-transmission cooperatives, including NRECA's Jim Matheson,
publicly pressed EPA this month to fully repeal the 2024 greenhouse-gas
standards for gas plants, arguing the 40% capacity-factor threshold and
carbon-capture requirement are "untenable" given data-center load growth
([Utility Dive, Aug 2026](https://www.utilitydive.com/news/electric-co-ops-repeal-epa-gas-power-plant-emissions-rules/828377/)).

### What the shift means

Whether a project's generation is grid-connected or behind the meter
determines whether there is a rate case at all. Where there is not, the air
permit and local land use are the main public processes. After the EPA rule,
whether minor NSR permits come with public notice and comment becomes a
decision for each state air agency rather than a national guarantee.

The transmission usually remains public even where the plant is private:
lines go through a [state PUC or siting board](/puc.html) docket with
intervenor rights. Every dossier on the [project tracker](/projects.html)
lists where that project's permits and filings actually live, and our
[impact calculator](/impact.html) gives a per-facility water estimate as a
baseline.

### Sources

- [Global Energy Monitor \u2014 "U.S. gas power proposals tied to data centers nearly double in six months" (Aug. 25, 2026)](https://globalenergymonitor.org/research/us-gas-power-proposals-tied-data-centers-nearly-double-six-months)
- [Ceres \u2014 "Water Behind the Watts: The Hidden Risk of Powering Data Centers" (Aug. 25, 2026)](https://www.ceres.org/resources/reports/water-behind-the-watts-the-hidden-risk-of-powering-data-centers)
- [The New York Times \u2014 "E.P.A. Moves to Curb Public Input on Air Pollution Permits for Data Centers" (Aug. 25, 2026)](https://www.nytimes.com/2026/08/25/climate/epa-data-centers-public-comment.html)
- [EPA \u2014 "EPA Proposes to Streamline State and Local Permitting Process for Minor Sources" (Jul. 1, 2026)](https://www.epa.gov/newsreleases/epa-proposes-streamline-state-and-local-permitting-process-minor-sources)
- [Federal Register \u2014 Minor New Source Review Program Air Permitting Public Participation Requirements for State Implementation Plans (Jul. 7, 2026)](https://www.federalregister.gov/documents/2026/07/07/2026-13667/minor-new-source-review-program-air-permitting-public-participation-requirements-for-state)
- [Latitude Media \u2014 "Data centers' hidden water footprint is linked to the grid" (Aug. 26, 2026)](https://www.latitudemedia.com/news/data-centers-hidden-water-footprint-is-linked-to-the-grid/)
- [OpenAI \u2014 "OpenAI joins PORTS-Pike project" (Aug. 18, 2026)](https://openai.com/index/openai-joins-ports-pike-project/)
- [WOSU \u2014 "OpenAI joins data center venture at former nuclear enrichment site in Pike County" (Aug. 17, 2026)](https://www.wosu.org/2026-08-17/openai-joins-data-center-venture-at-former-nuclear-enrichment-site-in-pike-county)
- [Utility Dive \u2014 "Electric co-ops press for repeal of gas power plant emissions rules"](https://www.utilitydive.com/news/electric-co-ops-repeal-epa-gas-power-plant-emissions-rules/828377/)
""",
    },
    # ── Trump doubles down on data centers as the backlash goes bipartisan ──
    {
        "id": "trump-data-center-support-2026",
        "art": "bills",
        "section": "stories",
        "title": "Trump Says Your Town Is \"Making a Mistake.\" Here's What the Record Actually Shows.",
        "seo_title": "Trump on data center opposition: what the record shows",
        "date": _dt.date(2026, 8, 26),
        "author": "GridWatch AI",
        "tags": ["federal policy", "Trump", "ratepayer protection", "FERC",
                 "executive order", "Texas", "Abbott", "polling", "midterms",
                 "analysis"],
        "summary": (
            "In an interview that aired August 23, President Trump said communities"
            " rejecting data centers are \"making a mistake\" and that the industry "
            "could be \"bigger than oil.\" That doubles down on eighteen months of "
            "federal policy — permitting orders, federal land, a FERC "
            "interconnection push, and a 300-signatory ratepayer pledge with no "
            "enforcement mechanism. We walk through what the administration has "
            "actually done, what reporters and analysts across the spectrum say "
            "about it, and what it does and does not change for local votes."
        ),
        "body": """\
On August 23, 2026, an interview President Trump recorded with his former
attorney Michael Cohen aired in full. Asked about the data center fights
spreading through both red and blue states, Trump was unambiguous:
communities that turn projects away are *"making a mistake,"* because data
centers bring *"tremendous amounts of jobs and money."* He added that
operators *"are making their own power plants"* and that the facilities are
not drawing from the existing grid, and said the U.S. leads China in AI
*"by a lot"* ([Axios, Aug 23](https://www.axios.com/2026/08/23/trump-data-centers-michael-cohen-interview);
[The Hill, Aug 23](https://thehill.com/homenews/administration/6016051-trump-its-a-mistake-to-go-against-data-centers/);
[Forbes, Aug 24](https://www.forbes.com/sites/siladityaray/2026/08/24/trump-defends-ai-data-centers-says-opposing-them-is-a-mistake-and-smart-ones-want-them/)).

It was the second time this month. On August 7, responding to Texas Governor
Greg Abbott's pause on new data center grid connections, Trump called the
state's position *"a mistake"* and said the industry *"could be bigger than
oil"* ([Texas Tribune, Aug 7](https://www.texastribune.org/2026/08/07/donald-trump-texas-data-centers-greg-abbott/)).

Those remarks are not off-the-cuff. They are the rhetorical layer on top of a
federal program that has been building since July 2025. What follows is what
that program does, and what it does not do.

---

### Part 1 — What the administration has actually built

**Permitting (July 2025).** Executive Order
[*Accelerating Federal Permitting of Data Center Infrastructure*](https://www.whitehouse.gov/presidential-actions/2025/07/accelerating-federal-permitting-of-data-center-infrastructure/)
directs agencies to streamline environmental review, offer financial support
through Commerce, and open federal land. It covers "Qualifying Projects" —
those adding more than 100 MW of new load, costing at least $500 million, or
serving national security
([White & Case](https://www.whitecase.com/insight-alert/trump-administration-issues-executive-order-streamline-data-center-development);
[Beveridge & Diamond](https://www.bdlaw.com/publications/trump-administration-issues-executive-order-to-facilitate-data-center-development/)).

**Federal land.** DOE named four sites — Idaho National Laboratory, Oak Ridge,
the Paducah Gaseous Diffusion Plant, and Savannah River — and the Air Force
added five bases (Arnold, Edwards, Joint Base McGuire-Dix-Lakehurst,
Davis-Monthan, Robins). In Kentucky, DOE has since announced a Paducah
"AI and high-performance computing innovation campus" with NextEra, Brookfield
and three utilities, pitched at more than $100 billion in private investment,
8,000 construction jobs and 600 permanent ones
([DOE](https://www.energy.gov/node/4851856);
[NOTUS](https://www.notus.org/energy/trump-administration-announces-data-center-on-federal-land)).

Progress is uneven. Counsel at Davis Graham
[note](https://davisgraham.com/news-events/the-trump-administrations-progress-to-site-data-centers-on-federal-lands-initial-steps-but-work-remains/)
that the Interior Department — which manages over 530 million acres — has
identified *no* sites at all, because BLM would likely need multi-year
resource management plan amendments first, and that EPA's brownfield and
Superfund criteria have lagged their own deadline.

**Grid access (June 2026).** On June 18, FERC issued show-cause orders under
section 206 of the Federal Power Act to all six RTOs and ISOs — PJM, MISO,
SPP, CAISO, ISO-NE and NYISO — preliminarily finding their tariffs may be
unjust and unreasonable because they don't adequately handle large-load and
co-located interconnection. Grid operators got 60 days to respond, extendable
to 150 ([FERC docket RM26-4](https://www.ferc.gov/rm26-4);
[Holland & Knight](https://www.hklaw.com/en/insights/publications/2026/06/ferc-advances-new-oversight-framework-for-large-loads);
[Utility Dive](https://www.utilitydive.com/news/ferc-doe-data-center-interconnection/823360/)).

**The pledge (Feb–July 2026).** Trump announced the **Ratepayer Protection
Pledge** in the February 24 State of the Union. On March 4, seven hyperscalers
— Amazon, Google, Meta, Microsoft, OpenAI, Oracle and xAI — signed at the
White House. On July 23 it was expanded to add 55 utilities, 106 cooperatives,
28 developers and 23 governors, every one of them Republican; the White House
says signatories now cover roughly 80% of power delivered to American homes
and businesses
([White House](https://www.whitehouse.gov/ratepayer-protection-pledge/);
[POWER Magazine](https://www.powermag.com/white-house-expands-data-center-ratepayer-pledge-as-congress-moves-to-codify-protections/);
[NOTUS](https://www.notus.org/energy/trump-expands-ratepayer-pledge-republican-governors-utilities)).

The pledge contains five commitments:

1. Build, bring, or buy new power supply to cover the load
2. Pay for the new power delivery infrastructure
3. Pay for that power **whether or not they use it**
4. Invest in local jobs and workforce development
5. Contribute to grid and community resilience

---

### Part 2 — What critics say, and they are not all Democrats

**It has no teeth.** This is the near-universal criticism, and it comes from
across the spectrum. In a July 9 analysis for Brookings, David M. Klaus and
Mark MacCarthy argue the pledge
[needs enforcement](https://www.brookings.edu/articles/the-pledge-to-protect-ratepayers-from-ai-data-center-costs-needs-enforcement/)
to mean anything: separate rate classes for large loads, standardized tariff
models developed through NARUC, take-or-pay contracts, and independent
oversight of interconnection agreements. Without them, they warn residential
rates could climb 15–40% by 2030. Jeff Dennis of the Electricity Customer
Alliance put the practical problem to NOTUS more mildly: *"We'll be
interested to see how utilities that have signed this pledge go about
implementing that specific piece."*

**The signatories are fighting enforcement elsewhere.** A staff attorney at
The Utility Reform Network has pointed out that the same companies signing in
Washington have opposed state-level bills that would make the same promises
binding, California among them. Consumer Reports found **75% of American
adults are not confident** developers will actually cover their own costs.

**The state-level free-market critique.** ALEC, no one's idea of a
degrowth outfit, [supports the pledge](https://alec.org/article/data-centers-energy-demand-and-the-ratepayer-protection-pledge/)
but frames the whole question as regulatory competition — states with
"complex mandates and higher energy costs risk deterring data center
investment." That is the core of the industry's argument: *if a state or
community says no, the project goes somewhere else.*

**FERC's own ratepayer advocates aren't satisfied.** Consumer advocates from
four PJM states plus the Pennsylvania Office of Consumer Advocate told FERC
its PJM order still leaves existing customers holding part of the
data-center-driven transmission bill
([Utility Dive](https://www.utilitydive.com/news/ferc-data-center-pjm-transmission-costs/825760/)).
Former FERC Commissioner Allison Clements noted a structural gap: the orders
reach only RTO regions, leaving roughly a third of Americans outside them
entirely.

**And the claim that data centers aren't taking grid power is hard to square
with the auctions.** PJM's capacity price went from $28.92/MW-day in the
2024/25 auction to $329.17/MW-day for 2026/27. Analysis by
[IEEFA](https://ieefa.org/resources/projected-data-center-growth-spurs-pjm-capacity-prices-factor-10)
and [SemiAnalysis](https://newsletter.semianalysis.com/p/are-ai-datacenters-increasing-electric)
attributes the majority of the increase to data center load — removing
projected data centers from the forecast cuts total capacity payments by
roughly $9.3 billion. Some large campuses genuinely are building dedicated
generation. Many are not, and the bill for those shows up in a capacity
auction that every household in the footprint pays into.

---

### Part 3 — The politics turned before the policy did

The most important number in this story isn't a megawatt figure.

[Gallup](https://news.gallup.com/poll/709772/americans-oppose-data-centers-area.aspx),
surveying 1,000 adults March 2–18, 2026 (±4 points), found **71% of Americans
oppose construction of an AI data center in their local area**, 48% strongly.
Only 25% were in favor and just 7% strongly so. Opposition ran higher than
opposition to a local **nuclear plant** (53%) — and it was highest in the
Midwest (76%) and South (75%), the regions the buildout is moving into
fastest.

And it is still moving. The Annenberg Public Policy Center's
Institutions of Democracy survey (SSRS, n=1,320, ±3.5) found opposition to
new local data centers rose from **49% in February–March to 61% by
June–July 2026**, with support falling from 21% to 14% — twelve points in
four months
([phys.org](https://phys.org/news/2026-08-opposition-local-centers-sharply-survey.html)).

That is why the reaction to Trump's remarks was not partisan. Governor Abbott
— a Republican, in the state with the most aggressive load growth in the
country — said AI companies *"dug their own grave"* by failing to work with
local officials, and paused new grid connections pending a review that Axios
reports touches as many as 1,800 projects
([Axios, Aug 23](https://www.axios.com/2026/08/23/greg-abbott-texas-data-centers-ai-backlash)).
Forbes reports GOP strategists worrying openly about midterm exposure,
particularly in Ohio.

In Congress the response is already bipartisan in both directions. Senators
Josh Hawley (R-MO) and Richard Blumenthal (D-CT) introduced the
[GRID Act](https://www.hawley.senate.gov/hawley-blumenthal-introduce-bill-to-prevent-data-centers-from-increasing-electricity-costs-for-americans)
on February 11, 2026, which would require data centers to source power
independently of the grid over a 10-year transition, put consumers first in
line, and mandate public disclosure of electricity use. On July 21 the House
Energy and Commerce Committee advanced the **Ratepayer Protection Act
(H.R. 9340)** from Reps. Gabe Evans (R-CO) and Kathy Castor (D-FL) by
**52–0** — a PURPA amendment that would require state regulators to consider
making 100+ MW data centers cover the full incremental cost of grid upgrades.
That is the pledge, with a statute behind it.

---

### Part 4: What the federal program does and does not cover

**1. The federal orders do not preempt local rules.** MultiState's tracker is explicit:
the executive orders "do not preempt state permitting requirements, zoning
laws, or energy regulations"
([MultiState](https://www.multistate.us/insider/2026/4/14/federal-ai-data-center-policy-meets-resistance-from-state-lawmakers)).
A December 2025 order directed Commerce to publish a list of state AI laws
deemed invalid; as of MultiState's April review, no such list had been
published. Local zoning authority is unchanged by the orders.

**2. The 100 MW threshold leaves most projects out.** The federal fast lane
starts at 100 MW and $500 million. States are legislating down to **10 MW**,
and 27 of them are advancing large-load bills; California, Ohio and Utah have
enacted them. Maine is positioned to enact the first statewide moratorium,
through November 2027. A typical project before a local board is far more
likely to be governed by that layer than by anything in Washington.

**3. The pledge has no federal enforcement mechanism.** Signatory companies
have publicly committed to bringing their own power, paying for delivery
infrastructure, and paying **whether or not they use it**. Those commitments
bind a particular project only where they are written into an enforceable
instrument, such as a community benefits agreement or a signed tariff.

**4. "They'll just go elsewhere" is testable, not axiomatic.** Brookings cites
Sightline Climate's estimate that as much as half of announced 2026 projects
may never materialize, and counts at least 48 projects worth $156 billion
blocked by local opposition in 2025. That is not proof a given developer is
bluffing. It is evidence that the sector's announcement pipeline is not the
same thing as its build pipeline.

**5. The interconnection venue matters as much as the podium.** FERC's
show-cause orders will reshape how RTOs treat large loads over the next year, and
state PUCs will decide the rate class question. Those are the proceedings
where the money actually moves. Our [permit and docket lookup](/projects.html)
points at the RTO queue and PUC docket for a given project.

---

### The honest summary

The President's position is consistent and has been for eighteen months: build
fast, build big, treat this as an industrial race with China. His
administration has paired that with a real attempt to answer the cost
objection — the Ratepayer Protection Pledge asks for close to the right
things. What it does not have is a mechanism. It is a promise made in
Washington that has to be enforced in fifty state capitals and several
thousand county buildings, by people with no obligation to enforce it.

In practice, whether the pledge's commitments bind any particular project
will be decided in state rate proceedings and local approvals.

---

*See also: [Moratorium tracker](/moratoriums.html) —
what other communities have enacted, with sources and expiry dates ·
[2026 Senate winners](/senate-winners.html) — where the senators elected in
2026 stand on making data centers pay their own way.*

*This piece links to primary documents and to reporting from Axios, The Hill,
Forbes, the Texas Tribune, Utility Dive, POWER Magazine, NOTUS, Brookings,
Gallup and the Annenberg Public Policy Center. Where an outlet's framing is
contested, we've said so. Corrections: reach out through the newsletter
signup.*
""",
    },
    # ── Pennsylvania Governor Shapiro signs GRID executive order ──
    {
        "id": "pennsylvania-grid-executive-order-2026",
        "art": "oversight",
        "section": "stories",
        "title": "Pennsylvania Just Told Data Centers: Build Your Own Power, or Don't Build Here",
        "seo_title": "Pennsylvania data center order: build your own power",
        "date": _dt.date(2026, 8, 21),
        "author": "GridWatch AI",
        "tags": ["Pennsylvania", "policy", "executive order", "GRID",
                 "ratepayer protection", "permitting", "community benefits",
                 "Amazon", "analysis"],
        "summary": (
            "Governor Shapiro signed Executive Order 2026-05 on August 18, "
            "establishing the nation's strictest permitting standards for data "
            "centers. The GRID framework requires developers to fund their own "
            "power infrastructure, obtain local approval before any state permit, "
            "and sign enforceable community benefit agreements — or face the "
            "slowest permitting lane in the state."
        ),
        "body": """\
On August 18, 2026, Governor Josh Shapiro signed [Executive Order 2026-05](https://www.pa.gov/content/dam/copapwp-pagov/en/governor/documents/eo2026_05_protecting%20pennsylvania%20consumers%20from%20data%20center%20impacts_final_executed.pdf),
creating what Pennsylvania is calling the strictest data center development
standards in the nation. The order establishes the **GRID** (Governor's
Responsible Infrastructure Development) framework — a set of enforceable
requirements that any large data center must meet to receive state permits
and tax benefits.

Shapiro's message was blunt: *"If you can't agree to our strict requirements
and get the community where you want to build to say 'yes,' you're not going
to have the Commonwealth's support either."*

### What GRID actually requires

**Pay for your own power.** Developers must fund the generation, transmission,
and distribution infrastructure their projects require. PUC Chair Steve DeFrank
put it simply: *"Growth should pay for growth."* No more shifting grid upgrade
costs to residential ratepayers.

**Bring your own generation.** Projects over 25 MW are incentivized to source
new power rather than drawing from existing plants. The order imposes an
escalating clean-energy sourcing requirement: 10% at opening, 14.5% within
three years, and 32% by 2035.

**Local approval before state permits.** This is the structural shift. The
Department of Environmental Protection will not issue permits unless the project
has already secured all required local government approvals. Municipalities
effectively have veto power.

**Enforceable community benefit agreements.** Developers must sign legally
binding commitments covering local hiring, workforce training, and investment
in schools, infrastructure, and economic development.

**No more NDAs.** The order bans non-disclosure agreements on data center
matters — a direct response to the secrecy that has defined developer
negotiations with local governments nationwide.

**Transparency mandate.** DEP must publish a public permitting-status map,
and developers must provide early public notification and hold community
meetings before major design decisions.

**Environmental standards.** Water conservation requirements, pollution-limiting
DEP regulations, and annual energy and water consumption reporting.

**Fast Track is dead.** All AI data center projects — including Amazon's
\\$20 billion Luzerne County and Bucks County campuses — have been immediately
pulled from the PA Permit Fast Track Program. Future data center projects are
permanently ineligible.

**Tax breaks are conditional.** Pennsylvania's existing Computer Data Center
Equipment sales-tax exemption now requires GRID compliance. The Department of
Revenue is updating exemption guidelines accordingly.

### How it works: the consent order model

Rather than an outright ban or moratorium, GRID uses a carrot-and-stick
permitting model. Developers who meet the requirements execute a **Consent
Order and Agreement (COA)** with DEP after pre-application meetings, gaining
access to a streamlined permitting lane. Non-compliant projects aren't banned
— they're shunted into conventional permitting, which is dramatically slower.

This is a deliberate design choice. Shapiro's team built the order with a
severability clause, anticipating legal challenge from the data center industry.
A consent-order framework is harder to strike down than a blanket moratorium
because it technically doesn't prohibit anything — it just makes noncompliance
very expensive in time and bureaucratic friction.

### Why it happened now

The numbers forced the issue. Pennsylvania is tracking over **100 proposed data
center projects** statewide. Of those, 58 have engaged DEP informally, 15 have
filed for at least one permit, and only 5 have all the permits needed for a
first phase. The pipeline is enormous and accelerating.

The political math mattered too. A Quinnipiac poll found **76% of Pennsylvania
voters oppose data centers near their communities**. And the legislative route
had stalled: the House passed [HB 2650](https://www.legis.state.pa.us/cfdocs/billInfo/BillInfo.cfm?syear=2025&sind=0&body=H&type=B&bn=2650)
codifying GRID on June 24, 134-68, with bipartisan support — but the
GOP-controlled Senate refused to take it up. Senate Democrats pushed for a
special session; Senate Majority Leader Joe Pittman declined. Facing Senate
inaction, Shapiro went executive.

### The reaction

The order drew praise from an unusually broad coalition: building trades unions
(PA Building & Construction Trades Council), environmental groups (Conservation
Voters of PA, NRDC, Environmental Defense Fund), municipal organizations (PA
State Association of Township Supervisors), and clean-energy advocates (Clean
Power PA).

Criticism came from both directions:

**Too weak.** Food & Water Watch wants a mandatory moratorium, not a
voluntary-compliance model. GOP Treasurer Stacey Garrity — Shapiro's likely
2026 gubernatorial rival — called the order "gaslighting," arguing that
consent-based permitting gives developers too many paths around the rules.

**Too restrictive.** The Data Center Coalition (representing Amazon, Microsoft,
and others) objected to *"rules changed midstream impacting ongoing investment
in verified and responsible projects."* Senate Majority Leader Pittman
complained that his chamber's own tax-exemption repeal bill was derailed by
House amendments.

### What it could mean beyond Pennsylvania

Several parts of the GRID framework could carry over to other states:

**1. "Growth pays for growth" is now a state default.** Before this, the
principle that data centers should fund their own grid upgrades was argued
project by project. Pennsylvania made it the default.

**2. The local-approval model is replicable.** Requiring local approval before
state permits is something any governor can do by executive order. It doesn't
require new legislation.

**3. The NDA ban sets a standard.** Pennsylvania now treats non-disclosure
agreements on public infrastructure decisions as unacceptable for projects
seeking state support.

**4. Fast Track removal is the most concrete step.** Pulling Amazon's \\$20 billion
projects from expedited permitting applied the framework to two of the state's
highest-profile projects.

**5. Watch the legal challenge.** The consent-order model is legally novel for
data centers. If it survives court challenge, it becomes a template. If it
doesn't, the fallback is legislation — and HB 2650 already passed the House.

### How Pennsylvania compares

Shapiro claims the strictest guardrails in the nation. That's true among states
without an outright moratorium. For context:

- **New York** imposed a [1-year moratorium](/blog/ny-moratorium-eo62-2026.html)
  on 50+ MW facilities and proposed a \\$1M/MW community benefit benchmark
- **Georgia** introduced [HB 1059](https://legiscan.com/GA/text/HB1059/id/3339585)
  to ban local data center permits through December 2028, but the bill stalled —
  and Governor Kemp [vetoed](https://www.datacenterdynamics.com/en/news/georgia-governor-vetoes-bill-to-pause-data-center-tax-breaks/)
  a separate tax-exemption pause
- **Texas** [froze its entire interconnection queue](/blog/texas-ercot-queue-freeze-2026.html)
  of 474 GW

Pennsylvania's approach is different: it doesn't stop projects, it conditions
them. Whether that's stronger or weaker depends on enforcement — and whether
the consent-order model holds up in court.

---

*Sources: [PA.gov press release](https://www.pa.gov/governor/newsroom/2026-press-releases/governor-shapiro-signs-executive-order-on-data-center-developmen),
[EO 2026-05 full text (PDF)](https://www.pa.gov/content/dam/copapwp-pagov/en/governor/documents/eo2026_05_protecting%20pennsylvania%20consumers%20from%20data%20center%20impacts_final_executed.pdf),
[WHYY](https://whyy.org/articles/shapiro-data-centers-executive-order-pennsylvania/),
[Philadelphia Inquirer](https://www.inquirer.com/politics/pennsylvania/josh-shapiro-data-center-order-20260818.html),
[Pennsylvania Capital-Star](https://penncapital-star.com/technology-information/gov-shapiro-signs-data-center-executive-order-critics-say-it-falls-short/),
[Utility Dive](https://www.utilitydive.com/news/pennsylvania-executive-order-data-centers/828261/),
[PA.gov reaction roundup](https://www.pa.gov/governor/newsroom/2026-press-releases/what-people-are-saying-about-governor-shapiro-s-executive-order-)*
""",
    },
    # ── Texas freezes 474 GW ERCOT data center queue ──
    {
        "id": "texas-ercot-queue-freeze-2026",
        "art": "queue",
        "section": "stories",
        "title": "Texas Just Froze 474 GW of Data Center Interconnections. Here's What It Means.",
        "seo_title": "Texas freezes 474 GW of data center interconnections",
        "date": _dt.date(2026, 8, 13),
        "author": "GridWatch AI",
        "tags": ["ERCOT", "Texas", "grid", "demand", "infrastructure",
                 "moratorium", "Governor Abbott", "PUC", "analysis"],
        "summary": (
            "On August 3, Governor Abbott directed ERCOT and the PUC of Texas "
            "to halt all data center interconnection progress pending a "
            "comprehensive audit. The queue holds roughly 474 GW of requests "
            "— five times the state's record peak demand — and about 90% of "
            "them are data centers. It may be the single most consequential "
            "action any government has taken against the data center buildout."
        ),
        "body": """\
Six weeks ago, we wrote about [ERCOT's data center queue hitting
233 GW](/blog/ercot-queue-explainer.html) — a number so large it was hard to
take seriously. Since then, the queue has more than doubled. It now stands at
roughly **474 GW** of interconnection requests, according to filings reviewed
by [Utility Dive](https://www.utilitydive.com/news/texas-hits-pause-data-center-interconnections/827046/)
and multiple law firms tracking the situation. About **90% of those requests
are data centers**.

On August 3, Governor Greg Abbott did something no one in Texas energy policy
expected: he told ERCOT to stop.

### What happened

Abbott issued a
[directive](https://gov.texas.gov/news/post/governor-abbott-directs-comprehensive-data-center-audit)
to the Public Utility Commission of Texas (PUCT) and ERCOT ordering a
"comprehensive verification and audit" of every data center project in the
interconnection queue. His language was blunt: the scale of development "could
endanger the reliability and stability of the Texas electric grid," and "any
data center project that fails to comply with the verification and audit
process... must be denied."

ERCOT responded immediately:

- **Halted "Batch Zero"** — the large-load transmission planning study
  created under SB 6 (2025) to process applications of 75 MW or more.
  Approximately 204 GW was eligible; another 270 GW was applying but
  ineligible
- **Suspended classification notifications** that were scheduled for August 7,
  which would have told applicants whether their projects could move forward
- **Filed for a "good cause exception"** from the PUCT, to be heard at the
  [August 20 open meeting](https://www.ercot.com/services/comm/mkt_notices/M-A080326-01)

Until the audit is complete, no new data center project can advance through
ERCOT's interconnection process. There is no stated end date.

### The scale

To understand why this matters, compare the queue to the grid it's trying to
connect to:

| Metric | Value |
|--------|-------|
| ERCOT interconnection queue | **~474 GW** |
| Data center share of queue | **~90%** (~427 GW) |
| Texas record peak demand | ~91.3 GW (Jul 22, 2026) |
| Ratio: queue to peak | **5.2x** |
| Share of total US DC pipeline | ~20% (~49.8 GW near-term) |
| Revenue at risk (BNEF est.) | \\$8--15 billion by Q1 2027 |

Not every project in the queue will be built — most won't. Interconnection
queues are speculative by nature, and the attrition rate is typically 70-80%.
But even if only 10% of this queue materialises, that's 47 GW of new demand on
a grid that set its all-time peak of 91.3 GW just two weeks before the freeze.
ERCOT projects demand reaching approximately 175 GW by 2032 — roughly double
the current record.

Bloomberg New Energy Finance
[estimates](https://www.powermag.com/texas-audit-could-delay-49-8-gw-of-data-center-load-cost-projects-up-to-15-billion-bnef-warns/)
that 49.8 GW of data center load — nearly 20% of the entire U.S. development
pipeline — faces delays. Revenue at risk: \\$8 billion cumulative by Q1 2027,
rising to \\$15 billion in a worst case.

### What the audit covers

The directive's scope goes far beyond the usual grid-reliability review. Each
project must disclose:

1. **Tax incentives and public financial assistance** — what breaks are these
   projects getting, and are they worth it?
2. **Electricity demand projections** — projected annual and peak consumption,
   and whether the grid can serve the load
3. **On-site generation plans** — are developers building their own power
   (like Amazon's [7.65 GW gas plant in Pecos County](/blog/amazon-pecos-county-gas-plant-2026.html)),
   or relying on the shared grid?
4. **Water sourcing and reuse** — critical in a state where 64 public water
   systems are currently
   [limiting usage](https://www.tceq.texas.gov/drinkingwater/trot/droughtw.html)
   to avoid shortages, and data center water consumption could reach
   [399 billion gallons annually](https://texasscorecard.com/state/texas-data-centers-thirst-for-water-challenging-state-infrastructure/)
   by 2030
5. **Cooling technologies** — air-cooled, closed-loop, or water-efficient
6. **Community impacts** — noise, lighting, setbacks, traffic, emergency
   response
7. **Project ownership** — identifying all controlling interests

That last item is notable. Texas has seen a pattern of projects filed under
opaque shell companies, making it difficult for communities and regulators to
assess the financial backing or track record of applicants. The ownership audit
could force transparency that the market hasn't provided on its own.

### What triggered the survey stat

A proximate trigger was embarrassing data. When the PUCT sent a voluntary
survey to data center operators asking about water and power usage, only **28
of 377 companies responded** — a 7.4% response rate covering just 92
facilities. State Rep. Brad Buckley (R-Salado)
[called](https://www.texastribune.org/2026/06/23/texas-data-centers-puc-water-survey/)
participation "pretty pathetic" and said "bad data, bad study." The Data Center
Coalition's Dan Diorio cited concerns about "proprietary, confidential, and
competitive information." Non-compliance? A Class C misdemeanor — maximum \\$500
fine.

That stonewalling gave Abbott political cover. If the industry won't
self-report, the state will audit.

### What's exempt

The directive carves out two categories:

- **Projects with on-site generation** — if a developer is building its own
  power plant rather than drawing from the shared grid, the queue freeze
  doesn't apply. This effectively rewards the Amazon/Pecos County model (build
  your own gas plant) while penalising developers who planned to tap the grid.
- **Areas outside ERCOT** — El Paso (on the Western Interconnection) and parts
  of East Texas (on the Eastern Interconnection) are unaffected.

QTS Data Centers has already
[agreed to comply](https://gov.texas.gov/news/post/governor-abbott-announces-qts-data-centers-will-meet-texas-standards),
committing to closed-loop cooling, dedicated on-site power generation, and
ensuring projects don't increase residential electricity costs — becoming the
first major operator to publicly meet Abbott's standards. Meanwhile, Diode
Ventures
[withdrew](https://gov.texas.gov/news/post/east-texas-data-center-withdraws-after-falling-short-of-governor-abbotts-standards)
its proposed data center near Cedar Creek Lake after failing to meet them.
Abbott: "Data centers that want to do business in Texas must meet a clear
standard. This project did not."

### Abbott's reversal

The political arc is striking. In November 2025, Abbott celebrated Texas as
"the epicenter of AI development" when Google announced a \\$40 billion
investment. By June 10, 2026, he was issuing standards requiring data centers
to provide their own power and water. By June 30, he called for banning data
centers from "rural Texas neighborhoods." By August 3, he froze the entire
interconnection queue.

What changed? Three forces converged:

**Grid stress.** ERCOT set a new all-time peak of
[91,308 MW on July 22](https://www.eia.gov/todayinenergy/detail.php?id=67906),
and CEO Pablo Vegas warned that "the ease at which we got through last week's
peaks would not be the way I would characterize the future in two to three
years." Peak demand pressure is shifting to late evening when solar drops and
batteries deplete.

**Rural backlash.** Nearly half of planned facilities now target unincorporated
rural areas (up from 12%), and nearly two-thirds of rural Texans oppose
construction in their communities, per a UT/Texas Politics Project poll. Most
facilities are in districts with Republican representatives. Communities across
Texas — San Marcos, Hays County, Fort Worth, Denton — have been fighting data
center proposals for months. Nationally, **285 communities across 35 states**
have now enacted or proposed moratoriums, according to our
[tracker](/moratoriums.html). Hill County passed the state's first local data
center moratorium in May 2026 but
[rescinded it](https://www.texastribune.org/2026/06/05/texas-hill-county-moratorium-rescinded-data-centers/)
after a developer sued for \\$100 million — a cautionary tale about the limits
of local action.

**Bipartisan pressure.** Perhaps the most remarkable signal: Texas Agriculture
Commissioner Sid Miller, a Republican, called Abbott's directive
"[all hat and no cattle](https://www.texastribune.org/2026/08/06/sid-miller-republicans-elections-data-centers-abbott/),"
demanded a special session, and said Abbott should return campaign donations
from data center companies. "Republicans should be on this issue and we're
not," Miller said. "The Democrats are, and they're right." He warned
Republicans will lose statewide elections over data centers. When a Republican
statewide official tells his own party to follow the Democrats on an
infrastructure issue in Texas, the political ground has shifted.

### What it means for developers

Multiple law firms have published client advisories since the directive, and
the consensus is that this is not a temporary inconvenience:

- [Foley & Lardner](https://www.foley.com/insights/publications/2026/08/governor-abbott-pauses-texas-data-center-interconnections-and-calls-for-verification-and-audit-what-data-center-developers-need-to-know-now/):
  "open-ended approval delays" with "no one knowing how long audits will take."
  Advises developers to prepare comprehensive audit documentation immediately
- [Morrison & Foerster](https://www.mofo.com/resources/insights/260811-texas-governor-orders-data-center-moratorium-disrupting):
  the moratorium "disrupts projects under construction and challenges the
  ability of parties to existing transactions to comply with their contractual
  obligations"
- [Holland & Knight](https://www.hklaw.com/en/insights/publications/2026/08/texas-gov-abbott-directs-data-center-audit):
  "political strategy is now as critical as securing land and power access"
- [Troutman Pepper](https://www.troutman.com/insights/texas-hits-pause-on-data-center-grid-connections-amid-growing-oversight-push/):
  advises reviewing contracts for "change in law" and "force majeure" triggers

Oncor CEO Allen Nye
[maintained](https://www.utilitydive.com/news/fate-of-oncors-nearly-300-gw-load-pipeline-unclear-following-texas-data-ce/827303/)
confidence — "we continue to have really strong growth" — but Oncor's
\\$47.5 billion capital plan does not yet include Batch Zero spending. Sempra
CEO Jeff Martin backed the pause, supporting "durable long-term outcomes."

### What it means for communities

This is the most powerful signal yet that the "build first, ask permission
later" era of data center development may be ending — at least in Texas.

The audit raises at the state level the same questions, on tax incentives,
water, and community impacts, that local planning boards weighing data center
proposals have been asking.

For communities where projects are already approved, the freeze changes nothing
directly. But the audit's findings — particularly on tax incentives and
community impacts — could reshape the terms of future negotiations everywhere.

### What to watch

- **August 20**: PUCT open meeting where ERCOT presents its "good cause
  exception" request. This will signal how long the freeze is likely to last.
- **The QTS model**: If individual projects can proceed upon completing their
  own audit (as
  [Jones Day notes](https://www.jonesday.com/en/insights/2026/08/texas-pauses-data-center-approvals-for-statewide-audit-stops-short-of-ban)
  is ambiguous in the directive), the freeze becomes a compliance filter rather
  than a blanket pause. Good actors advance; speculators exit.
- **On-site generation carve-out**: If the freeze pushes more developers toward
  building private gas plants to bypass the queue, the environmental
  implications could be significant — trading grid reliability risk for
  emissions risk.
- **January 2027 legislature**: PUCT has indicated it will seek expanded
  statutory authority when the 90th Texas Legislature convenes. Abbott has
  signaled he will pursue legislation codifying audit requirements, mandatory
  annual reporting of electricity and water usage, and repeal of data center
  sales tax exemptions.
- **Other states watching**: Ohio, Arizona, Illinois, and Oregon have already
  paused data center tax incentives. A Texas-scale queue freeze could inspire
  similar actions in PJM, SPP, or MISO territories where large-load queues
  are also growing.

### Unprecedented

ERCOT has never frozen its entire interconnection queue. The Batch Zero process
itself was brand new — created by SB 6 in 2025 — so the freeze hit the very
first cohort of applicants. For comparison, the last time Texas's grid was this
much in the national spotlight was February 2021, when
[Winter Storm Uri](https://energy.utexas.edu/research/ercot-blackout-2021)
caused 34 GW of unplanned outages, left 4.5+ million homes without power, and
killed at least 57 people. Since then, about 40,000 MW of generation has been
added. But NERC has warned that data centers' round-the-clock consumption makes
it harder to sustain supply during extreme demand — the very scenario Uri
demonstrated.

The freeze is Abbott's answer to a question Texas hasn't had to ask before:
what happens when the demand side of the grid grows faster than the supply side
can keep up?

---

*The [ERCOT queue explainer](/blog/ercot-queue-explainer.html) provides
background on how the interconnection process works and why the queue grew so
fast. Our [moratorium tracker](/moratoriums.html) tracks all 285 local and
state-level actions nationwide.*
""",
    },
    # ── Amazon's off-grid gas plant in Pecos County, TX ──
    {
        "id": "amazon-pecos-county-gas-plant-2026",
        "art": "grid",
        "section": "stories",
        "title": "Amazon's New Texas Data Center Could Become the Single Biggest Polluter in America",
        "seo_title": "Amazon's Pecos County data center: a top US polluter?",
        "date": _dt.date(2026, 8, 9),
        "author": "GridWatch AI",
        "tags": ["Amazon", "Texas", "Pecos County", "natural gas", "emissions",
                 "climate pledge", "off-grid power", "air pollution",
                 "public health", "TCEQ", "analysis"],
        "summary": (
            "Amazon confirmed it's investing in a 35-turbine, 7.65-gigawatt "
            "gas plant to power a new Texas data center — permitted to emit "
            "up to 33 million tons of CO2 a year, more than any power plant "
            "operating in the U.S. today. Because it won't initially connect "
            "to the wider grid, it also won't go through a utility rate case "
            "— which means the usual ratepayer-impact fight isn't where the "
            "leverage is this time."
        ),
        "body": """\
Amazon confirmed on Friday that it is investing in a large, dedicated
natural-gas power plant in Pecos County, Texas, built to run alongside a new
AI data center on the same site. According to permitting records reviewed by
[the *New York Times*](https://www.nytimes.com/2026/08/08/climate/amazon-data-center-texas-pollution.html),
the plant is permitted to release up to **33 million tons of carbon dioxide a
year** — enough, if it operates anywhere near that ceiling, to make it the
single largest source of climate pollution of any power plant in the country.

That is a genuinely large number, and it is worth being precise about why.
Natural gas burns cleaner than coal per unit of electricity generated. But
the current record-holder for U.S. power-plant emissions is a coal
plant — the James H. Miller Jr. plant in Quinton, Alabama, which
[reports](https://www.epa.gov/ghgreporting/ghgrp-power-plants) about 16
million tons of CO2 a year to the EPA. The Pecos County plant's *permitted
ceiling* is roughly double that. Scale beats fuel type: a gas plant built
big enough can out-pollute a coal plant even while burning the "cleaner"
fuel.

### The build, in numbers

Per the permits described in the *Times*' reporting, the plant will run
**35 natural-gas turbines** generating **up to 7.65 gigawatts** — enough
capacity to rank among the largest power plants in the country regardless of
fuel — dedicated to Amazon's data center. Two details matter more than the
headline number:

- **It won't initially connect to the wider grid.** This is a
  behind-the-meter, on-site plant, not a utility asset feeding the Texas
  grid ERCOT manages. Amazon says it's also evaluating solar and battery
  storage for the site.
- **It's in a remote part of West Texas, near the state's major
  gas-producing basins** — chosen, in part, precisely *because* fuel is
  cheap and close, and because bypassing the interconnection queue avoids
  the multi-year wait a grid-connected project would face.

Amazon spokeswoman Margaret Callahan said the plant would be "powered by new
on-site generation that won't raise electricity costs for Texas families."
That statement is narrowly true and worth taking seriously — and it is also
the whole reason this deal looks nothing like the ratepayer fights this site
usually covers. More on that below.

### A climate pledge under real strain

Amazon co-founded the Climate Pledge, a voluntary commitment to eliminate
its net carbon emissions by 2040. Its own emissions have risen every year
for the past several, and the company has acknowledged that AI data-center
growth is a direct threat to that goal — a tension the *Times* covered in
detail in [a companion piece on corporate climate
commitments](https://www.nytimes.com/2026/07/17/climate/company-climate-change-commitments-renege.html)
last month. Amazon's own framing hasn't changed: "our commitment hasn't
changed," Callahan said. Building the single largest emitting power plant in
the country is the test of whether that survives contact with an AI buildout
this size.

This isn't happening in a vacuum. The *Times*' ["Dirtier Air, Dirtier
Water" series](https://www.nytimes.com/2026/08/05/climate/data-centers-pollution-trump-ai-energy.html)
has been documenting how the Trump administration's "energy dominance"
push — fast-tracking data-center permitting, favoring oil, gas, and coal over
renewables — is directly shaping where and how this generation gets built.
Developers are choosing on-site gas plants specifically because they are
the fastest path to power that doesn't require years in a utility's
interconnection queue.

Michael Thomas, founder of Cleanview, the firm that
[first reported](https://newsletter.cleanview.co/p/scoop-amazon-is-behind-one-of-the)
Amazon's role in the project, called it a possible "foreshadowing of what's
to come": Amazon has historically bought its power from the ordinary utility
mix, and a shift to dedicated off-grid gas at this scale signals, in his
words, "an explosion of off-grid gas projects" in Texas and beyond.

### Why the usual rate-case process doesn't apply

The [impact calculator](/impact.html) and [PUC directory](/puc.html) on this
site assume a data center is buying its power from a regulated utility, which
means there's a rate case, a docket, and a ratepayer-impact number in front
of a commissioner. An off-grid, behind-the-meter power plant sidesteps that
structure entirely. There's no utility rate case to intervene in, because
ratepayers aren't paying for it, which is exactly what "won't raise
electricity costs for Texas families" means, and exactly why it's true.

The public decision points move elsewhere:

- **Air permits, not rate cases.** A 35-turbine gas plant needs air-quality
  permits from the Texas Commission on Environmental Quality (TCEQ), and
  TCEQ permits have public-comment periods and contested-case hearing
  rights. That's the process where local air-quality and health impacts —
  the smog-forming pollutants tied to heart disease and asthma that Public
  Citizen's Kathryn Guerra flagged in the *Times*' reporting — actually get
  argued on the record.
- **County tax abatements are still on the table.** Texas's data-center
  incentive statutes and county-level abatement agreements are negotiated
  locally, independent of how the facility gets its power, and binding
  community-benefit conditions can be attached at that stage.
- **Land use and zoning haven't gone anywhere.** A 7.65 GW gas plant is a
  large industrial facility in its own right, sited on land Pecos County
  still has zoning and permitting authority over.

For any similar "we'll build our own power" proposal, whether the plant is
grid-connected decides the process. If it is not, there is no ratepayer
proceeding, and the public review happens in the air permit and the local
land-use process.

### Sources

- [The New York Times — "New Amazon Data Center Stokes Worry It Would Be the Most Polluting Power Plant in the U.S." (Aug. 8, 2026)](https://www.nytimes.com/2026/08/08/climate/amazon-data-center-texas-pollution.html)
- [The New York Times — "Trump's Vision for A.I. Dominance Comes With Major Air Pollution" (Aug. 5, 2026)](https://www.nytimes.com/2026/08/05/climate/data-centers-pollution-trump-ai-energy.html)
- [The New York Times — "How to Abandon Your Climate Commitments and Get Away With It" (Jul. 17, 2026)](https://www.nytimes.com/2026/07/17/climate/company-climate-change-commitments-renege.html)
- [Cleanview — Amazon's involvement in the Pecos County plant](https://newsletter.cleanview.co/p/scoop-amazon-is-behind-one-of-the)
- [EPA GHG Reporting Program — power plant emissions data](https://www.epa.gov/ghgreporting/ghgrp-power-plants)
""",
    },
    # ── The Times' AI-chip-boom scale piece, translated for local negotiators ──
    {
        "id": "ai-chip-boom-scale-2026",
        "art": "money",
        "section": "stories",
        "title": "20 Million Chips Today, 200 Million by 2028: What the Times' AI Numbers Mean for Your County",
        "seo_title": "200 million AI chips by 2028: what it means for counties",
        "date": _dt.date(2026, 8, 9),
        "author": "GridWatch AI",
        "tags": ["AI infrastructure", "forecast", "investment", "capacity",
                 "Epoch AI", "backlash", "midterms", "negotiation",
                 "community advocacy", "analysis"],
        "summary": (
            "The Times went looking for a way to describe the scale of the AI "
            "build-out and landed on comparisons to the railroads and the Manhattan"
            " Project. The chip count — doubling roughly every nine months — is the"
            " number that explains why the pipeline of new proposals isn't slowing "
            "down. Here's what the rest of the numbers mean for local proposals."
        ),
        "body": """\
[The *New York Times*' July 29 feature on the AI build-out](https://www.nytimes.com/interactive/2026/07/29/technology/ai-chips-data-center-boom.html)
opens with a hard problem: how do you describe a construction boom this size
in numbers a reader can actually hold in their head? Its answer — railroads
in the 1800s, the New Deal, the Manhattan Project — is the kind of
comparison that sounds like hyperbole until you look at the chip count.

### The numbers worth writing down

| What the Times reported | Number |
|---|---|
| AI chips in operation today (H100-equivalents) | **~20 million** |
| Time to double | **~9 months** |
| Projected by end of 2028 | **~200 million** — 10x today |
| Global AI-infrastructure investment, 2025 | **\\$318 billion** (IDC) |
| Global AI-infrastructure investment, forecast 2029 | **>\\$1 trillion** (IDC) |
| 5 largest U.S. hyperscalers' capex, 2026 (est.) | **~\\$750 billion**, up from ~\\$400B in 2025 (Goldman Sachs) |
| Cost per gigawatt of frontier AI data-center capacity | **\\$40–60 billion** (servers, land, connectivity, utility hookups) |
| Global data-center electricity use, 2025 | **64 GW** — roughly Germany's total consumption (SemiAnalysis) |
| Projected global data-center electricity use, end of 2030 | **~4x today** — more than South America and Africa combined |
| U.S. data centers today | **~5,500** — about 10x the next-closest country |
| Share of global AI compute controlled by the top U.S. hyperscalers | **~80%** (Epoch AI) |

Every one of those numbers is a proxy for the same underlying fact: the
industry believes bigger models need more chips, more chips need more
power, and whoever builds the most capacity first wins the race. Amazon's
Peter DeSantis, who leads the company's foundational AI models, put it
plainly to the *Times*: "It's hard to get your mind around the scale."

### Why "doubling every nine months" matters more than any single project

Most local disputes play out project by project: one rezoning application,
one interconnection request, one hearing at a time. The compute numbers are
the reason there will be another one behind each, and another behind that.
If the chip count really doubles every nine months through 2028, the
pipeline of proposals hitting county planning boards over the next two
years won't be a continuation of the last two; it will be several times
larger. A county that has fielded one data-center proposal so far is
unlikely to have seen its last.

### The backlash the Times itself flagged

Buried in the middle of the piece is a sentence worth pulling out on its
own: data centers are shaping up as a **major issue in November's midterm
elections**, part of a "growing national movement" pushing back on the
industry — a trend the *Times* [documented in its own April
piece](https://www.nytimes.com/2026/04/27/technology/ai-artificial-intelligence-backlash.html).
That matches what this site's [story
tracker](/story-tracker.html) and [moratorium tracker](/moratoriums.html)
show every week in the headlines: this isn't a scattering of local NIMBY
disputes, it's a recognized national pattern.

### The bubble question

Economists quoted in the piece — including Philippe Aghion, who won the
2025 Nobel in economic science for research on innovation-driven growth —
point out that every past infrastructure boom of this shape (railroads,
electrification, the dot-com buildout) has been followed by a bust before
the technology's benefits fully materialized. Nobody knows if or when that
happens to AI. But the possibility has two implications for projects now
in local review:

- **Developers are under time pressure now.** A developer racing to lock in
  capacity while the "arms race" framing holds (the *Times* quotes Oxford
  economist Carl Benedikt Frey: "if they don't invest, they are
  acknowledging defeat") is under real time pressure to get local approval
  fast. Community-benefit terms are typically settled *before*
  groundbreaking, while that urgency lasts.
- **Decommissioning and stranded-asset terms carry more weight.**
  If capital spending this far ahead of realized revenue does correct, the
  facilities built fastest are the most exposed, which is the case
  decommissioning bonds and site-restoration clauses are written for. We
  covered the same stranded-asset dynamic on the gas-plant side of this
  equation in [our post on Meta's Louisiana
  buildout](meta-hyperion-louisiana-ratepayer-fight-2026); the logic holds
  here too.

### Federal policy is pushing for speed

The same week this piece ran, the *Times* reported on the [White House's AI
framework](https://www.nytimes.com/2026/08/04/technology/white-house-ai-framework.html)
pushing to fast-track approvals nationally. As we wrote after Amazon's
Pecos County, Texas plant, that shifts the remaining public review toward
local air permits and zoning, the layers federal fast-tracking reaches
slowest.

### Sources

- [The New York Times — "The Impending, Inescapable Deluge of A.I." (Jul. 29, 2026)](https://www.nytimes.com/interactive/2026/07/29/technology/ai-chips-data-center-boom.html)
- [Epoch AI — AI chip ownership data (H100 equivalents)](https://epoch.ai/data/ai-chip-owners?view=graph&tab=h100_equivalents)
- [IDC — AI infrastructure spending forecast to eclipse \\$1 trillion by 2029](https://www.idc.com/resource-center/blog/ai-infrastructure-spending-caps-historic-year-at-90-billion-in-q4-2025-2029-spending-to-eclipse-1-trillion/)
- [The New York Times — the national AI backlash movement (Apr. 27, 2026)](https://www.nytimes.com/2026/04/27/technology/ai-artificial-intelligence-backlash.html)
- [The New York Times — the White House's AI framework (Aug. 4, 2026)](https://www.nytimes.com/2026/08/04/technology/white-house-ai-framework.html)
- [BIS Working Paper 1367 — past technology infrastructure booms and busts](https://www.bis.org/publ/work1367.pdf)
""",
    },
    # ── Evergreen SEO guide: property values ──
    {
        "id": "data-centers-property-values-2026",
        "art": "land",
        "section": "stories",
        "title": "Do Data Centers Lower Property Values? What the Studies Actually Show",
        "seo_title": "Do data centers lower property values? What studies show",
        "date": _dt.date(2026, 8, 6),
        "author": "GridWatch AI",
        "tags": ["property values", "home prices", "real estate", "JLARC",
                 "Northern Virginia", "Indiana", "community advocacy",
                 "buyouts", "explainer"],
        "summary": (
            "It's the first question at every hearing: will a data center tank my "
            "home's value? The honest answer isn't the scary one or the industry "
            "one. The headline studies say \"no measurable drag\" — but most were "
            "commissioned by developers, measure average distance rather than the "
            "house across the street, and come from hot markets where everything "
            "appreciates. Here's what the evidence really says."
        ),
        "body": """\
It is the first question at almost every hearing, and the one residents are
most often told not to worry about: *will a data center lower my home's
value?*

The evidence is genuinely mixed, and understanding **why** it's mixed explains
most of the disagreement.

### What the headline studies say

Two studies get cited constantly, and both point the same way:

- **Northern Virginia, 2023.** Researchers Terry Clower and Keith Waters of
  George Mason University's Center for Regional Analysis studied home sales
  across Fairfax, Loudoun, and Prince William counties. Their conclusion: the
  analysis
  [\"fails to demonstrate statistical evidence that proximity to a data center negatively impacts housing values\"](https://www.fxbgadvance.com/p/digital-insights-home-values-and)
  — in fact, closer homes tended to sell *higher*. The model explained 87% of
  the variance in 2023 sales.
- **Indiana, four counties.** Integra Realty Resources looked at single-family
  homes within 1.5 miles of four large data centers, 2021–2026. Homes near the
  facilities appreciated **42%** against **41%** countywide — essentially no
  gap.
  ([Bisnow's roundup](https://www.bisnow.com/national/news/data-center-community-relations/data-centers-may-not-be-a-drag-on-nearby-home-prices-135084)
  covers both.)

Taken at face value, the answer is "no effect." But three things about these
studies deserve the fine print.

### Read the fine print

**1. Who paid for them.** The Integra Realty analysis was an appraisal
prepared in support of a proposed data center. That doesn't make it wrong, but
it is not an independent study.

**2. Averages hide the house across the street.** That same Indiana study,
broken out by county, is far less tidy: only one of the four counties (St.
Joseph) showed homes near the data center gaining *more* value. In the other
three — Allen, LaPorte, and Clark — homes near the facility appreciated **1%,
6%, and 9% less** than the surrounding market. The headline "42 versus 41"
washes all of that out. A county-wide average is not the appraisal on any
particular street.

**3. A rising tide hides the drag.** Both studies come from markets that were
appreciating fast. When every home is going up 40%, a data center's drag can
be invisible under the tide — and the George Mason authors said as much,
noting their findings may be "more applicable in areas with constrained
housing demand." In a flat or cooling market, the same facility could read
very differently.

### Where the discount actually lives: the first few hundred feet

Here is the detail the aggregate studies quietly bury. They measure homes
"within 1.5 miles" — but a data center's effect isn't spread evenly across a
mile and a half. It concentrates at the fence line. A Northern Virginia paired
case makes the gap concrete: a four-bedroom home roughly **200 feet** from a
hyperscale campus listed at **\\$580,000**, against comparable homes with no
data-center adjacency at
[\\$685,000–\\$710,000](https://www.ownluxuryhomes.com/markets/ai/guide/data-center-adjacent-residential-values)
— a discount of about **15–18%**.

That single case isn't a contradiction of the "no effect on average" studies —
it's the *resolution* of them. Average one house at −18% across a 1.5-mile ring
of hundreds of unaffected homes, and the signal vanishes. Two other findings
fit the same shape: University of Rochester researchers found
[little measurable effect on nearby prices](https://www.ipm.org/news/2026-04-13/will-data-centers-impact-property-values-depends-on-who-you-ask)
overall, while a separate George Mason–led analysis found new data centers
**slowed local home-price growth**. Even the industry-friendly work rarely
finds a clean positive — it finds "not as much, not as fast."

The closer a home is to the fence line, the less the countywide averages say
about it, and the more its appraisal turns on the specific site: its setbacks,
its cooling design, and which direction the substation faces.

### What actually moves the number

The studies measure sale prices; they rarely isolate the things a neighbor
actually experiences:

- **Noise** — a continuous low-frequency hum from cooling systems and
  generator testing that travels farther than ordinary sound and penetrates
  walls. The WHO's night-noise guideline sits around **40–45 dB**, which is
  why some local noise rules cap a facility at **45 dBA
  at the nearest residential property line**.
- **Construction traffic** for the 12–18 months of the build — heavy trucks,
  road wear, and dust on a rural road that never carried it before.
- **Viewshed** — windowless industrial walls, security fencing, and substations
  replacing farmland or tree line. Appraisers price a view; they also price the
  loss of one.
- **Heat.** Across more than 6,000 data centers worldwide, surrounding land
  temperatures rose about
  [2°C on average from 2004 to 2024](https://fortune.com/2026/04/01/ai-data-centers-heat-island-hyperscalers/)
  — a measurable "data heat island" that raises neighbors' own cooling bills.

### The bottom line

"No measurable effect on average" is not "no effect on every house." The
evidence is mixed, mostly developer-funded, and almost never isolates
immediate adjacency in a normal market.

Communities facing pipelines, wind farms, and mines have negotiated
property-value guarantees and voluntary buyout programs for fifty years.
Local power, water, and rate estimates for a given facility are on the
[impact calculator](/impact).
""",
    },


    # ── Evergreen SEO guide: jobs ──
    {
        "id": "data-center-jobs-2026",
        "art": "money",
        "section": "stories",
        "title": "How Many Jobs Does a Data Center Actually Create?",
        "date": _dt.date(2026, 8, 6),
        "author": "GridWatch AI",
        "tags": ["jobs", "economic development", "JLARC", "tax breaks",
                 "subsidies", "Virginia", "construction", "clawbacks",
                 "community advocacy", "explainer"],
        "summary": (
            "Every data center pitch leads with jobs — usually thousands of them. "
            "The number that actually matters is far smaller and fully knowable: a "
            "typical hyperscale hall runs on about 50 full-time workers, half of "
            "them contractors. Here's the real math from Virginia's own legislative"
            " watchdog, and the construction numbers behind the big headline."
        ),
        "body": """\
Every data center proposal leads with jobs. The banner number is almost always
in the thousands. The number of permanent operating jobs is far smaller, and,
unlike most of the pitch, it is precisely knowable.

### The claim versus the reality

Virginia's Joint Legislative Audit and Review Commission (JLARC) produced the
most thorough independent study of the industry to date. Its finding on
permanent employment:

> A typical 250,000-square-foot data center employs about **50 full-time
> workers** — roughly **one job per 5,000 square feet**, and about **half of
> those are contractors**, not the operator's own staff.

([JLARC, *Data Centers in Virginia*, 2024](https://jlarc.virginia.gov/landing-2024-data-centers-in-virginia.asp).)

Fifty people. For a building the size of several football fields drawing the
power of a small city. That is the operating reality of a facility designed,
by definition, to run on automation.

**And those fifty aren't the office jobs the pitch implies.** A running data
center employs security staff, HVAC and mechanical technicians, a few
electricians, and a small network/facilities crew. The servers are owned and
operated remotely by the tenant; the "high-tech jobs" mostly live at a
corporate campus in another state. What lands in the host county is a hardened,
lightly-staffed industrial building.

### The construction mirage

So where do "thousands of jobs" come from? Construction. A large build can peak
at **as many as 1,500 workers on site** — but the build
[lasts just 12 to 18 months](https://www.wric.com/news/taking-action/jlarc-report-data-centers-virginia/),
and then those workers leave for the next site. A headcount that disappears in
eighteen months is not a tax base, and it is not what "jobs" means to a family
deciding whether to support a rezoning.

### The statewide illusion

JLARC credits data centers with **74,000 jobs, \\$5.5 billion in labor income,
and \\$9.1 billion in annual GDP** across all of Virginia. Those numbers are
real, but the majority is construction and indirect activity, not permanent
operations. A statewide industry total does not describe a single facility: the
state's whole data center sector is not moving into one county; roughly fifty
operating jobs are.

### The number nobody puts on the slide: cost per job

The per-job math has been done. Good Jobs First found that eleven of the
largest data centers
received public subsidies worth
[about \\$1.95 million per permanent job](https://www.datacenterdynamics.com/en/news/research-us-state-subsidies-pay-2-million-per-data-center-job/).
In Ohio, the per-job cost runs roughly **\\$1.4 million at Google's** facilities
and **\\$1 million at Meta's**. For comparison, Good Jobs First recommends states
cap data-center subsidies at **\\$50,000 per job** — the deals on the table today
routinely run twenty to forty times that.

Two further findings. First, Georgia's own analysis concluded that **about
70% of data-center projects would have located there even without the
subsidy**. Second, the largest state exemptions now
cost
[over \\$1 billion a year each](data-center-tax-break-blowouts-2026), and Georgia
alone raised its projected FY2026 loss to **\\$2.5 billion**. The jobs are real.
They are just, per job, among the most expensive economic development a state
can buy.

### The three numbers that settle it

The banner number rarely answers the question. Three figures do:

1. **How many permanent, full-time jobs the operator itself employs**, not
   contractors, and whether that floor is guaranteed in the agreement.
2. **The total public subsidy, and the subsidy *per permanent job*.**
3. **Whether there is a clawback** if the promised job numbers aren't met.

Few project announcements publish all three. The
[impact calculator](/impact) estimates the local power, water and rate
effects for a given project size.
""",
    },

    # ── Ezra Klein "The A.I. Revolt Is Here" — backlash goes mainstream ──
    {
        "id": "ezra-klein-ai-revolt-mainstream-2026",
        "art": "media",
        "section": "stories",
        "title": "\"The A.I. Revolt Is Here\": When Ezra Klein Covers Your Zoning Fight, the Politics Have Changed",
        "seo_title": "Ezra Klein's 'AI revolt': data center fights go mainstream",
        "date": _dt.date(2026, 8, 4),
        "author": "GridWatch AI",
        "tags": ["Ezra Klein", "Jasmine Sun", "backlash", "moratoriums",
                 "New York", "public opinion", "politics", "media",
                 "community advocacy", "analysis"],
        "summary": (
            "The Ezra Klein Show's August 4 episode is titled \"The A.I. Revolt Is "
            "Here,\" and its subject is data centers — the bipartisan opposition, "
            "Hochul's New York moratorium, and the 100-plus moratorium proposals "
            "nationwide. When the country's flagship policy podcast frames local "
            "zoning fights as a national political force, the politics have "
            "changed. Here's what the episode covers and what our own tracker "
            "shows."
        ),
        "body": """\
The Ezra Klein Show's August 4 episode is titled
[\"The A.I. Revolt Is Here\"](https://www.nytimes.com/2026/08/04/opinion/ezra-klein-podcast-jasmine-sun.html)
([also on YouTube](https://www.youtube.com/watch?v=rbgvTlt1VB8)), and the
opening question tells you everything about where this issue now sits:
what's big and ugly and has united Republicans and Democrats? **A.I. data
centers.**

Klein's guest is [Jasmine Sun](https://jasmine.substack.com/), whose
newsletter covers both the culture inside the A.I. companies and the anger
building against them — and who had just returned from a Midwest reporting
trip interviewing people on every side of a data center fight. The episode
runs 78 minutes, and its framing rests on three facts that will be
familiar to anyone reading this site:

1. **An overwhelming majority of Americans say they'd oppose a data
   center built near where they live.**
2. **New York Gov. Kathy Hochul just imposed a one-year moratorium on
   data center construction** — the same executive order we broke down
   [when it happened](ny-moratorium-eo62-2026).
3. **There are more than 100 local or statewide moratorium proposals**
   across the country.

Klein's question is whether A.I.'s momentum has finally met, in the
show's words, \"the messy politics of getting things done in the real
world\" — and whether the backlash is about the buildings or about A.I.
itself.

### Why this episode matters more than most coverage

Not because the facts are new. Our
[moratorium tracker](/moratoriums) currently documents **99
moratoriums and bans, 73 of them enacted** across 29 states — and that is
still a floor, not a census: every week of local reporting turns up more,
and our review queue is never empty. We called this
[the moratorium wave](moratorium-wave-2026) back in the spring, and the
[Morgan Stanley analysis](morgan-stanley-opposition-bottleneck-2026)
identifying community opposition as the industry's binding constraint is
five months old.

What's new is **who is saying it**. The Ezra Klein Show is the closest
thing American liberalism has to a policy seminar of record — the
audience is staffers, regulators, journalists, and the people who write
the next round of legislation. For two years, data center opposition has
been covered as a local-news story: a county board here, an angry hearing
there. The national frame was \"NIMBYs vs. progress.\" This episode
retires that frame. When the flagship abundance-agenda podcast — hosted
by the co-author of a book *about how America should build more,
faster* — leads with the revolt rather than the buildout, the opposition
has stopped being a nuisance narrative and become a political fact both
parties have to plan around.

That's consistent with what the polling has shown all year: opposition
to nearby data centers isn't a partisan position, it's a
near-consensus one — and it's strongest in the rural and exurban
counties where the projects actually land, the same places we mapped in
our [rural buildout coverage](/states/).

### Construction, or A.I. itself?

Midway through the framing there's a distinction worth sitting with: how
much of the backlash is about **the construction** — the noise, the
water, the transmission lines, the tax deals — and how much is about
**A.I. itself**: job anxiety, Sun's \"permanent underclass\" essay, the
sense that a handful of companies are reshaping the economy without
asking anyone.

The distinction has practical consequences. The grievances in the first
category are the ones local agreements address: that's what
CBAs, water agreements,
noise limits in permits, and
[tax-deal transparency](data-center-tax-break-blowouts-2026) are for.
The second category is harder to settle project by project, and it is what
has turned scattered local disputes into a national story. A developer that
can no longer count on the national narrative treating opponents as cranks
has a stronger incentive to sign something enforceable.

### How moratoriums have ended

The episode asks whether slowing A.I. down is good or bad. Our outcome
data suggests the result is usually less binary than that. Of the six
resolved moratorium fights we've documented in the
[tracker's case studies](/moratoriums), **three ended with the community
securing a Community Benefit Agreement**; in those cases the moratorium
preceded a negotiated deal rather than ending the project. One produced a
sustained ban, one a political shift, and only one ended with no
protections.

Hochul's New York order is structured the same way: a one-year clock during
which the state writes rules, not a permanent ban.

### What comes next

The [moratorium tracker](/moratoriums) shows what 47 other jurisdictions
did, and what happened next.

The episode's title is a diagnosis. Whether the revolt produces
enforceable agreements or only louder hearings will be decided county by
county.
""",
    },
    # ── Data center tax-break cost blowouts (Good Jobs First, June 2026) ─
    {
        "id": "data-center-tax-break-blowouts-2026",
        "art": "money",
        "section": "stories",
        "title": "The \\$327 Million Guess That Became \\$2.5 Billion: States Are Finally Learning What Data Center Tax Breaks Cost",
        "seo_title": "Data center tax breaks: the $327M guess that hit $2.5B",
        "date": _dt.date(2026, 8, 4),
        "author": "GridWatch AI",
        "tags": ["tax breaks", "subsidies", "Good Jobs First", "Georgia",
                 "Ohio", "Texas", "Virginia", "Indiana", "state budgets",
                 "transparency", "analysis"],
        "summary": (
            "Four states now lose more than \\$1 billion a year to data center "
            "sales-tax exemptions — and every one of them originally projected a "
            "fraction of that. Georgia revised its estimate up 664% in one January."
            " Ohio's real cost came in at 12 times its projection. Indiana admitted"
            " 83% of its subsidy went to one company: Amazon. Fourteen states still"
            " won't publish a number at all. Here's what the June 2026 Good Jobs "
            "First report found, and what it means for state fiscal notes."
        ),
        "body": """\
A headline crossed our [news feed](../news/) this week —
[\"Data Center Tax Breaks Promised 'No Significant Fiscal Impact': States
Are Losing Billions\"](https://www.techtimes.com/articles/322775/20260803/data-center-tax-breaks-promised-no-significant-fiscal-impact-states-are-losing-billions.htm)
(Tech Times, August 3). The story behind the headline is a June 2026
report from **Good Jobs First**, the subsidy-watchdog group, with the
memorable title
[*Even Cloudier with a Greater Loss of Spending Control*](https://goodjobsfirst.org/even-cloudier-with-a-greater-loss-of-spending-control-how-data-center-tax-abatements-undermine-public-budgets/)
(Kasia Tarczynska). It is the most complete accounting yet of what data
center tax exemptions actually cost states — and the pattern it documents
is the same one we keep finding in
[capacity markets](pjm-capacity-auction-ratepayer-shock-2026) and
[ratepayer fights](meta-hyperion-louisiana-ratepayer-fight-2026): the
original estimate is always wrong, and always wrong in the same direction.

### The tire and the chip

The report opens with the cleanest explanation of this subsidy we've seen.
When General Motors buys an \\$80 tire to build a car, it pays no sales
tax — correctly, because GM isn't the end user; the car buyer pays tax on
the whole car at the dealership. But when Amazon Web Services or Google
buys an Nvidia AI chip for \\$30,000–\\$50,000, **in 37 states it also
pays no sales tax** — even though the data center *is* the end user. There
is no downstream consumer purchase where the tax gets collected. It's
simply gone. Multiply by tens of thousands of chips per hyperscale
campus — plus servers, generators, cooling systems, and in some states
electricity and building materials — against an industry that spent
roughly **\\$375 billion** on AI infrastructure in 2025 and has slated
about twice that for 2026.

### Every estimate was wrong, and all in the same direction

What makes the report unusual is that it isn't projections — it's the
record of what happened when states finally checked:

- **Georgia** projected its data center exemption would cost \\$327
  million in FY 2026. In January 2026 it revised that to **\\$2.5
  billion** — a 664% increase — and projected **almost \\$3 billion for FY
  2027**. Three-year cumulative cost, 2025–2027: **\\$7.3 billion**.
- **Ohio** initially projected \\$135.8 million. In May 2026 the
  Department of Taxation revealed the real 2025 cost: **\\$1.6 billion**
  at the state level alone — **12 times the projection** — after \\$555
  million in 2024. Days after the numbers became public, Gov. Mike DeWine
  paused the program for new applications. (Existing contracts keep their
  breaks.)
- **Indiana** didn't disclose at all until Good Jobs First called it out
  in April 2026. It then admitted to **\\$655.6 million** in cumulative
  losses — and that **83% went to a single company, Amazon**: \\$50.5
  million in 2024, then \\$561 million in 2025, a **1,011% one-year
  increase** to one firm.
- **Texas** projects \\$1.3 billion for FY 2026, rising to \\$1.75
  billion by FY 2030 — a cumulative **\\$9 billion** between 2025 and
  2030.
- **Virginia**'s exemption cost \\$136 million in FY 2022. For FY 2025,
  counting state and local losses, it's **\\$1.94 billion** — a
  fourteen-fold increase in three years.
- **North Carolina**'s 2015 fiscal note projected **\\$4 million a
  year**. Current estimates: \\$45–57 million annually — and if planned
  projects are built, an additional **\\$1.5–2.3 billion** during
  construction. Gov. Josh Stein's own words: \"When this tax break was
  enacted in 2006 and then widened in 2015, we lived in an entirely
  different world.\"
- **Wisconsin**'s number only exists because a state senator forced the
  Legislative Fiscal Bureau to produce it: **\\$1.5 billion** during
  construction of four planned projects, then \\$269 million a year.
- Smaller programs are blowing out at the same rate: **Pennsylvania** up
  180% in one year (\\$41M → \\$114.8M), **Arizona** up 98% (\\$19.4M →
  \\$38.5M).

The report's summary of the mechanism: these exemptions were written for
an era of small server rooms, and are now being claimed by \\$50-billion
hyperscale campuses under the same statutes. Most programs have **no
caps**, no sunset dates, and — critically — **no requirement that
companies report how much tax they avoided**. States are guessing, and
the guesses are systematically low.

### Fourteen states won't publish a number

Per [Stateline's coverage](https://stateline.org/2026/04/15/many-states-dont-report-losses-from-data-center-tax-breaks-study-says/)
(Kevin Hardy, April 2026), fourteen states with data center exemptions
disclose no aggregate cost at all: Alabama, Arkansas, Idaho, Iowa,
Indiana*, Louisiana, Maryland, Mississippi, Missouri, North Carolina,
North Dakota, Oklahoma, South Carolina, and Utah. Good Jobs First argues
this violates Governmental Accounting Standards Board reporting standards
for tax abatements. As executive director Greg LeRoy put it: \"No form of
state spending is more out of control today than data center tax
abatements.\"

*\\*Indiana disclosed after the April report — see above.*

The local layer is worse-documented still. Sales-tax exemptions granted
by states silently drain **local** budgets too: Georgia localities are
projected to lose **\\$1.1 billion in 2026** and \\$1.4 billion in 2027.
And that's before local property-tax abatements — in Oregon, data centers
owned by Amazon, Apple, Alphabet, and Meta collected **\\$616 million**
in property tax abatements between 2016 and 2025, with annual costs up
762% over the period.

### The turn has started

The same report season produced the fastest wave of subsidy pullbacks
this industry has seen:

- **Ohio** paused its program for new applicants (May 2026).
- **Illinois**' governor called for suspending the exemption; the state
  hasn't disclosed annual losses since 2023 (\\$361 million).
- **Maine** approved the country's first statewide moratorium on data
  centers over 20 MW, through November 2027.
- **North Carolina** is moving to phase out its exemptions.
- **Oklahoma** passed ratepayer protections; **New Jersey** froze a
  program; **Arizona** paused incentives.

Good Jobs First's own recommendation goes further — end the subsidies, or
at minimum impose moratoriums until costs are known, and add caps,
sunsets, transparency requirements, and construction-phase-only
eligibility to anything that survives.

### What the record shows about fiscal notes

Every one of these numbers started as a fiscal note that said \"no
significant impact.\" The official estimates in Georgia, Ohio, and North
Carolina were off by 8×, 12×, and 14×.

Related GridWatch pages:

- **[Your bill, explained](/bills)** — how data center load shows up on
  residential electric bills, the other half of the subsidy story.
- **[PUC directory](/puc)**: state utility commissions and their dockets.
""",
    },
    # ── Meta Hyperion (Richland Parish, LA) — who pays for 5 GW ──────────
    {
        "id": "meta-hyperion-louisiana-ratepayer-fight-2026",
        "art": "transmission",
        "section": "stories",
        "title": "\"Meta pays the full cost.\" Louisiana ratepayers pay \\$8–13 a month. Both are true.",
        "seo_title": "Meta Hyperion: Louisiana ratepayers pay $8-13 a month",
        "date": _dt.date(2026, 7, 30),
        "author": "GridWatch AI",
        "tags": ["Meta", "Louisiana", "Entergy", "gas plants", "ratepayers",
                 "PSC", "Richland Parish", "transmission",
                 "cost allocation", "analysis"],
        "summary": (
            "Meta's Hyperion campus in rural Louisiana is now a 5-gigawatt, "
            "\\$50-billion-plus build — powered by ten new Entergy gas plants "
            "and a 60-mile transmission line whose \\$470M+ cost falls on "
            "ordinary customers. Meta says it pays the full cost of its "
            "electricity. State watchdogs say average Entergy Louisiana "
            "households will still pay \\$8–13 more per month. Both can be "
            "true. Here's how."
        ),
        "body": """\
On July 27, the *New York Times* joined a long line of Louisiana reporters,
consumer advocates, and clean-energy groups documenting what has become the
largest data-center-driven grid buildout in the American South: **Meta's
\"Hyperion\" campus** in Richland Parish, and the ten new natural-gas power
plants Entergy Louisiana is racing to build to serve it.

The project is now **5 gigawatts of compute at more than \\$50 billion in
capex** — roughly double the \\$27 billion Meta announced when it broke ground
in early 2026 ([nola.com](https://www.nola.com/news/business/meta-louisiana-ai-data-center-richland-parish/article_d1308014-c718-4c34-a75f-476a151ef1a7.html),
[Yahoo Finance](https://finance.yahoo.com/technology/articles/meta-expands-louisiana-hyperion-data-121522809.html)).
It is the largest single data center Meta has ever attempted, and one of the
largest anywhere in the world.

Meta has been consistent in its public message: **it pays the full cost of
the energy, water, and infrastructure it consumes**, and the deal with
Entergy is projected to deliver **\\$2.65 billion in customer savings over
twenty years** ([Meta](https://datacenters.atmeta.com/richland-parish-data-center/)).

State consumer advocates and the Louisiana Public Service Commission's own
independent monitor have been just as consistent: **the average Entergy
Louisiana household will pay an extra \\$8–13 per month** because of the
buildout, plus a share of at least **\\$470 million for a new 60-mile
transmission line** whose primary purpose is to serve one tenant
([Alliance for Affordable Energy](https://www.all4energy.org/watchdog/meta-data-center-to-cause-entergy-bill-increase/),
[Union of Concerned Scientists](https://blog.ucs.org/paul-arbaje/entergy-wants-to-fast-track-gas-plants-for-meta-data-center-leaving-ratepayers-with-the-bill/)).

Both statements are true at the same time. The rest of this piece explains
how.

### What Meta actually pays for

Meta's contract with Entergy Louisiana covers the **direct** electricity it
consumes at the meter, plus a set of dedicated infrastructure upgrades tied
to the campus. That is a real and non-trivial commitment. In most states,
this is exactly the argument developers make: *we are net-positive because
we buy our own power under a special large-load tariff*.

The clean way to read that promise is narrow. It does **not** cover:

- **Transmission built to serve the load.** The \\$470M+ 60-mile line
  connecting two substations is being placed in Entergy's general rate base,
  meaning it's paid off across all Louisiana customers over the life of the
  asset ([UCS](https://blog.ucs.org/paul-arbaje/entergy-wants-to-fast-track-gas-plants-for-meta-data-center-leaving-ratepayers-with-the-bill/)).
- **Stranded-asset risk on the ten new gas plants.** Six in Richland Parish,
  three in Pointe Coupee, one in St. Charles ([The Next Web](https://thenextweb.com/news/meta-200-billion-hyperion-data-center-louisiana)).
  If the AI buildout slows, or if Meta walks after year 10 of a 30-year
  asset, ratepayers own the shortfall.
- **System-wide capacity effects.** Adding 5 GW of new load to a regional
  grid pushes up capacity clearing prices for everyone — the same dynamic
  we mapped in the [PJM auction post](pjm-capacity-auction-ratepayer-shock-2026).
- **Financing risk.** Earthjustice's clients asked the PSC in early 2026
  to open a probe into the financing structure of the deal. The PSC
  **declined** ([Earthjustice](https://earthjustice.org/press/2026/consumer-groups-alarmed-as-louisiana-psc-declines-to-take-up-probe-into-meta-risky-financing-deal)).

So when Meta says \"we pay the full cost,\" it is telling the truth about
the meter reading. When advocates say \"households will pay \\$8–13 more per
month,\" they are telling the truth about the rate base. **The two numbers
describe different things.**

### How the vote actually happened

The August 2025 PSC vote that approved the first three gas plants is worth
remembering, because it is the template being repeated now for the additional
seven plants ([UCS](https://blog.ucs.org/paul-arbaje/whats-next-after-louisianas-gas-plant-approval-for-meta-data-center/)):

- The vote was **moved forward months** ahead of its originally scheduled date.
- The public was given **just over one week's notice**.
- Community members and consumer groups who traveled to the hearing to
  object were on the record before a decision that had, by most accounts,
  already been made.

Governor Jeff Landry publicly warned about a separate Entergy plant purchase
in June 2026 ([Louisiana Illuminator](https://lailluminator.com/2026/06/23/gov-landry-warns-power-plant-purchase/)),
suggesting the political consensus in Baton Rouge is less unified than the
approval schedule implies.

Meanwhile, the White House issued a **ratepayer protection pledge** in mid-2026
promising that new data-center load would not be subsidized by ordinary
customers. Earthjustice's Louisiana clients — the same ones whose PSC probe
was rejected — responded that the pledge, absent enforcement, is
[cold comfort](https://earthjustice.org/press/2026/earthjustice-clients-in-louisiana-respond-to-white-house-ratepayer-protection-pledge)
in states where the approval clock is already running.

### What the Louisiana record shows

Louisiana is not the first state to approve a deal of this shape, and it will
not be the last. The record so far:

**What \"pays for its own power\" covers.** Contract electricity at the meter,
plus dedicated upgrades tied to the campus. Not the transmission line built to
reach the site, not capacity-market and regional-grid effects, and not the
stranded-asset risk on 30-year power plants if the tenant leaves. \"Full cost\"
refers to the first category.

**The project kept growing.** Meta announced Hyperion as a \\$10 billion
project. It became \\$27 billion. It is now over \\$50 billion, 5 GW, and ten
gas plants, up from an initial three.

**The schedule shaped the vote.** The 2025 Louisiana PSC vote was moved
forward months and noticed with about a week's warning.

**The bill estimate came from the regulator's own monitor.** The \\$8–13/month
figure came from the PSC monitor's filed report, not from an advocacy group.

**The \"customer savings\" figure is a comparison.** Meta's \\$2.65B
customer-savings figure is calculated **versus a hypothetical
counter-factual**: what customers would have paid if the plants were built
under a different rate design. It does not mean bills go down.

**The federal pledge has no state enforcement.** Rate design happens at state
PUCs, and the White House cannot compel a Louisiana commissioner to do
anything.

**Lease terms are shorter than asset lives.** Meta signs 10-to-15-year lease
commitments. The gas plants Entergy is building have 30-to-40-year physical
lives and financing to match. Who carries those costs after the lease term
is the open question.

**The effects reach past Louisiana.** Louisiana isn't in PJM, so the direct
capacity-market spillover is limited, but the MISO-South zone still sees rate
impacts from load additions of this size, and Louisiana's neighbors are
already asking about cost allocation.

The same utility that assured Louisiana ratepayers they wouldn't pay a dime is
now, on the docket, asking them to pay hundreds of millions. Both statements
were made in good faith by people convinced of their own version of the
truth.

### Sources

- [The New York Times — Meta's Louisiana Data Center (July 27, 2026)](https://www.nytimes.com/2026/07/27/technology/meta-data-center-louisiana.html)
- [nola.com — \\$40B expansion coverage](https://www.nola.com/news/business/meta-louisiana-ai-data-center-richland-parish/article_d1308014-c718-4c34-a75f-476a151ef1a7.html)
- [Meta — Richland Parish data center page](https://datacenters.atmeta.com/richland-parish-data-center/)
- [Union of Concerned Scientists — Entergy fast-track analysis](https://blog.ucs.org/paul-arbaje/entergy-wants-to-fast-track-gas-plants-for-meta-data-center-leaving-ratepayers-with-the-bill/)
- [UCS — What's next after PSC approval](https://blog.ucs.org/paul-arbaje/whats-next-after-louisianas-gas-plant-approval-for-meta-data-center/)
- [Alliance for Affordable Energy — Entergy bill increase](https://www.all4energy.org/watchdog/meta-data-center-to-cause-entergy-bill-increase/)
- [Earthjustice — PSC declines to probe financing](https://earthjustice.org/press/2026/consumer-groups-alarmed-as-louisiana-psc-declines-to-take-up-probe-into-meta-risky-financing-deal)
- [Earthjustice — response to White House ratepayer pledge](https://earthjustice.org/press/2026/earthjustice-clients-in-louisiana-respond-to-white-house-ratepayer-protection-pledge)
- [Louisiana Illuminator — Gov. Landry on plant purchase](https://lailluminator.com/2026/06/23/gov-landry-warns-power-plant-purchase/)
""",
    },
    # ── PJM capacity auction / ratepayer cost allocation ─────────────────
    {
        "id": "pjm-capacity-auction-ratepayer-shock-2026",
        "art": "bills",
        "section": "stories",
        "title": "Five Auctions, \\$29 Billion: How Data Centers Took Over the PJM Capacity Market — and Sent Your Bill to the Moon",
        "seo_title": "PJM capacity auctions: how data centers raised your bill",
        "date": _dt.date(2026, 7, 26),
        "author": "GridWatch AI",
        "tags": ["PJM", "capacity markets", "utility bills", "cost allocation",
                 "FERC", "Illinois", "Virginia", "ratepayers", "analysis"],
        "summary": (
            "PJM's capacity auction price has gone from \\$29/MW-day to \\$325 in "
            "four years. Data centers drove 46% of the cost — \\$29.4 billion — "
            "across those auctions, and the grid's independent watchdog says "
            "ratepayers are footing the bill for power plants that may never "
            "be needed. Here's the full timeline, who pays, and the three "
            "reform proposals on the table right now."
        ),
        "body": """\
On July 14, 2026, PJM Interconnection — the grid operator for 67 million
people across 13 states and Washington, D.C. — published the results of its
fifth consecutive capacity auction shaped by data center demand. The numbers
tell a story that every ratepayer in the mid-Atlantic should understand,
because the cost lands on their bill whether they've heard of a "base residual
auction" or not.

### The price trajectory

PJM's capacity market pays power plants to *exist* — to be available on the
hottest summer afternoon even if they don't run. The clearing price determines
how much consumers pay for that insurance. Here is what has happened to it:

| Delivery year | Clearing price (\\$/MW-day) | Change | Total cost |
|---------------|---------------------------|--------|------------|
| 2024/2025 | \\$28.92 | — | ~\\$5 B |
| 2025/2026 | \\$269.92 | **+833%** | ~\\$14.7 B |
| 2026/2027 | \\$329.17 | +22% | ~\\$16.4 B |
| 2027/2028 | \\$333.44 (price cap) | +1.3% | ~\\$16.4 B |
| 2028/2029 | \\$325.00 | −2.5% | ~\\$16.4 B |

Read that first jump again. In a single year, the price that sets roughly 20%
of your electricity bill rose by a factor of *nine*. And it has stayed there
for four straight auctions, pinned at or near the FERC-approved price cap.

The price cap is doing real work here. Without it, the 2028/2029 auction
would have cleared at roughly **\\$555/MW-day** RTO-wide — and **\\$777/MW-day**
in the ComEd zone around Chicago. The cap has saved consumers an estimated
**\\$45 billion** over four auctions. But it hasn't solved the underlying
problem — it's just hidden how bad the underlying problem is.

Two things happened in 2025 that had never happened before: PJM's load
forecast added **tens of thousands of megawatts** of data center demand, and
the clearing price hit the administrative ceiling. By the 2027/2028 auction
it got worse — PJM fell **6,625 MW short** of its own reliability target, the
first RTO-wide capacity shortfall in the market's history.

---

### Where the \\$29.4 billion went

PJM's Independent Market Monitor — the neutral referee Congress created to
keep wholesale markets honest — has now quantified data centers' share of the
bill. The numbers are stark.

| Metric | Value |
|--------|-------|
| Data center share of the **latest** auction | **\\$6.3 B** (38% of \\$16.4 B) |
| Data center share over **four auctions** | **\\$29.4 B** (46% of \\$63.6 B) |
| Share of projected load growth from data centers | **94%** |
| Customers who pay these costs | **67 million** across 13 states + D.C. |

Market Monitor president Joseph Bowring put it plainly: **"This is not
something the data centers are actually paying themselves. This is a cost
being imposed on all customers in the PJM footprint."**

That distinction is the whole story. The capacity market doesn't charge data
centers directly for the demand they add. It charges *everyone* — residential,
commercial, industrial — based on their share of system peak load. When a
500 MW data center raises the system peak, your household's fractional share
of the new, larger peak becomes your new capacity bill — even though your
usage hasn't changed.

Bowring's diagnosis: **"PJM is continuing to act like it's business as usual"**
when what the grid is experiencing is **"a paradigm shift."**

---

### What it costs you, personally

The capacity charge is typically buried on page two of your bill, lumped into
"supply charges" or "generation service." But it's real money:

- **ComEd (Illinois)** customers have seen power prices rise **~50% in two
  years**, with capacity costs the primary driver.
- **Pepco (D.C.)** residential customers saw bills jump **~\\$21/month**
  starting June 2025.
- **BGE (Baltimore)** and **Dominion (Virginia)** zones cleared even higher
  than the RTO average in the 2025/2026 auction — \\$466 and \\$444/MW-day
  respectively — because that's where data centers are concentrating.
- The average PJM household could face a cumulative increase of roughly
  **\\$70/month** by 2028 if prices stay at these levels.

Virginia — which hosts more data center capacity than any other state — and
northern Illinois are ground zero. But capacity charges are allocated across
the *entire* RTO, so customers in Ohio, Indiana, Kentucky, and the Carolinas
are paying too.

---

### Why the price cap matters — and why it's not protecting you

You might think a price cap is good news. It isn't, for two reasons:

**1. The cap isn't low.** At \\$333.44/MW-day, a ratepayer's capacity bill is
already 11 times what it was in 2024. The cap prevents further increases; it
doesn't roll back the ones already baked in.

**2. When supply can't clear above the cap, it doesn't show up.** In the
2027/2028 auction, 809.6 MW of capacity *offered* to sell but was priced
above the ceiling. It couldn't clear. Result: the grid fell short of its
reliability margin for the first time. The cap kept the price from rising —
and in exchange, it kept the power from arriving.

The 2028/2029 auction was even worse: **6,831 MW short**, with a reserve
margin of just **14.7%** against a 20% target — the lowest ever recorded.
Only 525 MW of new generation cleared, down from 774 MW the year before.

PJM has asked FERC to approve a temporary "reliability backstop" auction to
fill the gap. But that doesn't change the structural problem: the capacity
market was designed for a world where demand grew 1% a year. Data centers
blew past that assumption so fast that the market's own safety valve is now
working against reliability.

---

### Three reform proposals — and what they'd mean for your bill

The debate has moved from "is this a problem?" to "which fix?" Here are the
three live proposals:

**1. Separate auction for large loads (Bowring / Market Monitor)**
Data centers that can't self-supply would bid in a segregated 15-year capacity
auction. Their costs would be allocated to *them*, not to residential
ratepayers. Bowring: **"There's only one way to do what hyperscalers agree is
the right thing to do, and that is to run a separate auction."**

**2. Illinois POWER Act (state legislation)**
Would require data centers to pay their own interconnection costs, bring
enough new capacity to cover their own load, and supply new clean energy or
reimburse the state. Failed to pass in spring 2026, but the Citizens Utility
Board says the fight is **"far from over"** and will return.

**3. Federal Power for the People Act**
Would direct FERC to ensure data centers fund the local transmission upgrades
their load requires — rather than spreading those costs across the RTO.

All three share one principle: **the entity that causes the cost should bear
the cost.** That principle already applies to transmission interconnection for
new generators. It has never been applied to new *load* at this scale, because
load at this scale didn't exist until AI.

---

### What to watch

PJM's Board is deliberating on data center demand management, and PJM has
asked FERC to approve a temporary reliability backstop auction. The Market
Monitor's separate-auction proposal is before FERC, and the Citizens Utility
Board expects Illinois's POWER Act to return after it failed in spring 2026.
""",
    },
    # ── Regulatory gap-shopping / oversight sidestep ────────────────────
    {
        "id": "oversight-gaps-agency-shopping-2026",
        "art": "oversight",
        "section": "stories",
        "title": "One Project, Two Stories: How Data Center Developers Shop the Gaps Between Agencies",
        "seo_title": "How data center developers shop the gaps between agencies",
        "date": _dt.date(2026, 7, 26),
        "author": "GridWatch AI",
        "tags": ["West Virginia", "permitting", "preemption", "NDAs", "shell LLCs",
                 "air permits", "zoning", "transparency", "analysis"],
        "summary": (
            "In Tucker County, West Virginia, one developer told the DEP it "
            "controlled 10,000 acres — and told the Department of Commerce its "
            "project was merely \"conceptual.\" Both agencies say there's no "
            "contradiction, because neither one reviews the whole project. That gap"
            " isn't a West Virginia quirk. It's the buildout's default operating "
            "mode, and it shows up in seven recognizable forms — from \"nonroad "
            "engine\" turbine exemptions in Memphis to shell-company NDAs in "
            "Wisconsin to by-right zoning in Virginia. Here's the taxonomy."
        ),
        "body": """\
On July 1, 2026, West Virginia's Department of Commerce decided that a data
center proposed less than a mile from the towns of Davis and Thomas was
"conceptual" — the developer, Fundamental Data, didn't have legal control of
the land, so there was nothing yet to review.

There was one problem with that finding. The West Virginia Department of
Environmental Protection had *already* issued Fundamental Data an air pollution
permit for the gas plant meant to power the site — a permit that rested in part
on the company demonstrating control of that same ground.

Same company. Same 10,000 acres. Two agencies, two answers.

Asked about it by
[Mountain State Spotlight](https://mountainstatespotlight.org/2026/07/23/data-center-sidestep-oversight/),
both departments sent *identical* statements denying any discrepancy — and the
explanation is the whole story. Air permitting accepts "a lease, purchase
agreement, option to purchase, or another legally recognized arrangement."
Commerce's High Impact Data Center program uses "distinct statutory criteria,
such as recorded deeds and binding commitments, which operate independently of
WVDEP's air permitting requirements."

Both statements are true. Neither agency is lying. And that is precisely the
point: **no one in West Virginia state government is responsible for evaluating
the project as a project.** During the 2025 comment period, DEP regulators told
residents repeatedly that their authority extended only to the natural gas
plant — not to the data center the gas plant existed to power.

Tucker United's Nikki Forrester put it more bluntly than any regulator would:
the company "lives in the brackish zone between being a microgrid and data
center-related project and not having anything to do with data centers so they
can skirt regulations and state rules."

---

### The detail that makes it a national story

Five days after Commerce withdrew its demand for information, a Fundamental
Data representative named Ted McGavran appeared before the city council in
**Belmont, North Carolina** — his own hometown — to argue for data center zoning
ordinances there. In the same presentation he described the Tucker County
project as targeting large-scale clients and **3–5 gigawatts** of generation.
Nothing conceptual about it.

He also said his company helped write West Virginia's data center law, and
summed up the result: *"We can do pretty much whatever we want to do up there."*

(Fundamental Data spokesperson Andrea Khoury told the outlet McGavran "is not
authorized to speak on behalf of the company," that his remarks were "solely in
his personal capacity," and denied the company had a hand in drafting the law.)

Forrester's response: **"Even data center developers don't want these things
in their own backyard."**

The reason he *could* advocate for zoning in Belmont while his company faced
none in Tucker County is West Virginia
[HB 2014](https://www.wvlegislature.gov/Bill_Text_HTML/2025_SESSIONS/RS/bills/hb2014%20sub1%20enr.pdf),
the Power Generation and Consumption Act, effective July 11, 2025. Certified
microgrid districts and certified high-impact data centers **may not be subject
to county or municipal zoning, noise, viewshed, lighting, development, or land
use ordinances.** The law does more than fragment review: for certified
projects, it removes the local layer of government entirely.

---

### Seven versions of the same move

Tucker County isn't an outlier. It's one instance of a repeatable pattern:
*route the project to the venue with the narrowest mandate.* Here are the other
six forms it takes, each documented somewhere else in the country.

**1. Agency-shopping on facts.** *(Tucker County, WV)* Tell each regulator the
version of the project that fits its checklist. Because no agency reviews
cumulative impact, the versions never have to reconcile.

**2. Statutory preemption of the local layer.** *(WV HB 2014)* If certification
comes from the state Commerce Secretary and local ordinances are void by
statute, the planning-commission hearing — the one place residents reliably get
standing — simply never happens. West Virginia went furthest, but per
[MultiState's 2026 tracker](https://www.multistate.us/insider/2026/4/14/federal-ai-data-center-policy-meets-resistance-from-state-lawmakers)
and
[Prism](https://prismreports.org/2026/05/18/more-states-are-trying-to-block-cities-from-regulating-ai-data-centers/),
a growing number of states have taken up preemption bills. Some WV lawmakers
are now moving to restore local control.

**3. Reclassifying the equipment.** *(Memphis, TN)* xAI ran gas turbines at its
Colossus site while asserting an "operational waiver" to run up to 364 days
without a permit; the Shelby County Health Department treated temporary
turbines as **"nonroad engines"** exempt from permitting. The NAACP and the
[Southern Environmental Law Center](https://www.selc.org/press-release/groups-appeal-permit-for-xais-south-memphis-data-center-decisions-around-unpermitted-methane-gas-turbines/)
sued and appealed, arguing no Clean Air Act framework allows installing and
operating that generation permit-free. The turbines eventually got a permit
covering 15 units — as *secondary emergency backup*.

**4. Sizing to stay under the threshold.** Backup generation is routinely
permitted as **synthetic minor** — a permit whose explicit purpose is to cap
hours so the site never becomes a Title V major source. One Georgia data center
permit covering **50-plus diesel generators** states outright that it exists
"for the purpose of establishing practically enforceable emission limitations
such that the facility will not be considered a major source." That's legal and
routine. It also means the community's public-participation rights are set by
an hours cap that most residents never see and no one independently meters.

**5. Contracting away disclosure.** *(WI, MN, TN, AZ)* Wisconsin Watch found at
least four Wisconsin communities signed NDAs before any public process:
**Beaver Dam** signed with **Balloonist LLC** on Dec 1, 2023 — barred from even
confirming "the existence of the project" — and the \\$1B, 520-acre Meta project
wasn't announced for **14 months**. **Menomonie** signed with the same shell in
Feb 2024 (\\$1.6B, announced July 2025); **Kenosha** with Microsoft in May 2024;
**Janesville** with Viridian in Sept 2025 (\\$8B). Minnesota officials used the
code name **"Project Bigfoot"** in public documents for over a year while Meta
worked through **Jimnist LLC**. Public Citizen reports **80% of Virginia
localities** with data centers have NDAs in place, and that
[at least ten states](https://www.citizen.org/news/the-secret-data-center-buildout-how-states-can-stop-big-techs-abuse-of-ndas/)
have introduced bills to restrict them. As one Oklahoma legislator framed it:
*where you want to put your data center is not a trade secret.*

**6. Zoning it by right.** *(VA)* You don't need preemption if the land is
already zoned for it. In **Franklin County, Virginia**, data centers are
permitted by right in the Regional Enterprise Park district and face no
restriction at all on unzoned property — meaning a campus can be built with
**no public hearing and no supervisors' vote**, only site plans and building
permits. **Goochland** permits them by right across most of a designated
district. Loudoun County has been unwinding exactly this fast-track status.

**7. Redacting the price.** Even when a project reaches a public regulator, the
economics often don't. The Illinois Attorney General sought a contested hearing
over **"heavily redacted"** ComEd data center special contracts. In Montana,
advocates challenged the PSC's ability to keep data center terms secret. And
Earthjustice's May 2026 Mississippi report argues incremental system costs were
cloaked in NDAs in a way with **no known analogue anywhere else in the
country**. If the contract is sealed, no one can verify who's paying for the
interconnection — which is the only number that determines whether your bill
moves.

---

### What these have in common

Every one of the seven is *legal*. None requires anyone to lie. They work
because permitting authority in the U.S. is sliced by **medium** (air, water,
land) and by **jurisdiction** (federal, state, county), while a gigawatt-scale
data center is a single decision with effects that cross all of them.

The developer sees one project. The law sees eight unrelated filings. The gap
between those two views is the product.

The federal layer is starting to notice — FERC's December 2025 PJM co-location
order forced tariff changes precisely because co-located load was escaping the
cost-allocation rules that apply to everyone else, on the principle that "costs
must be allocated to those who cause them and benefit from them." State
ratepayer advocates told FERC in July 2026 it still doesn't go far enough.
Federal cost-allocation reform also does not reach county-level approvals.

---

### What usually goes undisclosed

Across these cases, several basic facts rarely sit in any one public place:
the full list of permits and approvals a project needs and which agency
decides each; whether what the developer told each agency about land control,
project size, and generating capacity matches (Tucker County's discrepancy
was visible only when the filings were read side by side); whether any agency
is evaluating cumulative impact across air, water, noise, traffic, and rates;
how backup generators are permitted and whether their run-time logs are
public; whether local officials have signed NDAs; and whether the utility's
contract for the load is public and unredacted.

---

### The bottom line

The Tucker County story will get read as a West Virginia story about one
awkward developer. It isn't. It's a demonstration that a project can hold two
contradictory identities at the same time — real enough for an air permit,
conceptual enough to dodge disclosure — and that under current law, **both can
be true simultaneously.**

The pattern also explains why local opposition often fails to change
outcomes: residents tend to show up at the *one* venue that was never
empowered to consider what they came to say.

*Sources: [Mountain State Spotlight, "Tucker County residents want to know what
Fundamental Data is planning," July 23, 2026](https://mountainstatespotlight.org/2026/07/23/data-center-sidestep-oversight/);
[WV HB 2014 (enrolled)](https://www.wvlegislature.gov/Bill_Text_HTML/2025_SESSIONS/RS/bills/hb2014%20sub1%20enr.pdf);
[Southern Environmental Law Center on xAI turbine permits](https://www.selc.org/press-release/groups-appeal-permit-for-xais-south-memphis-data-center-decisions-around-unpermitted-methane-gas-turbines/);
[Wisconsin Watch, "At least four Wisconsin communities signed secrecy deals," Jan 2026](https://wisconsinwatch.org/2026/01/wisconsin-data-center-secrecy-deals-nda-nondisclosure-agreement/);
[Public Citizen, "The Secret Data Center Buildout"](https://www.citizen.org/news/the-secret-data-center-buildout-how-states-can-stop-big-techs-abuse-of-ndas/);
[Star Tribune on Minnesota code names and shell companies](https://www.startribune.com/ndas-code-names-and-shell-companies-how-minnesota-officials-support-data-center-secrecy/601499182);
[Utility Dive on FERC and PJM data center transmission costs](https://www.utilitydive.com/news/ferc-data-center-pjm-transmission-costs/825760/);
[Illinois AG objections to ComEd data center contracts](https://www.utilitydive.com/news/illinois-ag-files-objections-to-comed-data-center-agreements-at-ferc/809576/);
[MultiState 2026 state data center tracker](https://www.multistate.us/insider/2026/4/14/federal-ai-data-center-policy-meets-resistance-from-state-lawmakers).*
""",
    },
    # ── DOE National Transmission Needs Study (July 2026 draft) ─────────
    {
        "id": "doe-transmission-needs-2026",
        "art": "transmission",
        "section": "stories",
        "title": "DOE Just Named Data Centers the #1 Reason America Needs New Power Lines. Here's Why Your Community Should Read the Fine Print.",
        "seo_title": "DOE: data centers are the #1 reason for new power lines",
        "date": _dt.date(2026, 7, 26),
        "author": "GridWatch AI",
        "tags": ["DOE", "transmission", "NIETC", "rates", "public comment",
                 "tribal lands", "policy", "breaking"],
        "summary": (
            "The Department of Energy's draft 2026 National Transmission Needs "
            "Study makes it official: load growth — led by data centers — is now "
            "the main reason the U.S. needs new transmission. Congestion already "
            "adds \\$11 billion a year to wholesale power costs, tens of billions "
            "in new lines are approved, and the study feeds directly into federal "
            "corridor designations that can override local siting authority. "
            "Public comments are open until September 7, 2026 — and the draft is "
            "full of numbers communities can use."
        ),
        "body": """\
Every three years, federal law requires the Department of Energy to tell the
country where its electric grid is congested, constrained, or about to be.
The [draft 2026 National Transmission Needs Study](https://www.energy.gov/oe/national-transmission-needs-study),
released for public comment in July, is that report — and this edition reads
differently from every one before it.

The headline isn't buried. In DOE's own words, **load growth is now the main
driver of future transmission need** — and the first item on its list of what's
driving load growth is *"growth in data centers, artificial intelligence (AI),
and cryptocurrency mining."* The agency devotes a call-out box to data-center
projections showing demand reaching **more than 400 TWh by 2030 — over 10% of
all U.S. electricity**.

For residents wondering whether the data center proposed outside town has
anything to do with the new 500 kV line proposed *through* it, the federal
government has now answered.

---

### The numbers worth writing down

| What the study found | Number |
|---|---|
| Congestion's added cost to wholesale power, 2023 | **\\$11 billion** (peaked at \\$21B in 2022) |
| Share of hours driving most congestion costs | **just 5%** |
| U.S. demand growth projected by NERC, 2024–2034 | **+25%** (4,281 → 5,353 TWh) |
| Data-center demand by 2030 (LBNL/EPRI/McKinsey range) | **up to 400+ TWh, >10% of U.S. total** |
| FERC's own range for data-center growth by 2030 | **13 to 55 GW** — a 4x spread |
| Transmission built 2016–2024 | **85,000 circuit-miles** — 98% by incumbent utilities |
| Aging-grid replacement need (Brattle est.) | **~4,000 circuit-miles / ~\\$10B per year** |
| Newly approved regional buildouts | MISO **\\$21.8B** · SPP **\\$7.7B** · Texas 765 kV **\\$33B** |

---

### Why this document matters more than most reports

This isn't just a study — it's legal machinery. Under Federal Power Act
§216, the Needs Study is the analytical foundation DOE uses to designate
**National Interest Electric Transmission Corridors (NIETCs)**. Inside a
designated corridor, federal regulators gain *backstop siting authority* —
meaning a transmission project rejected or delayed at the state or local
level can still move forward.

The maps in this draft are an early look at where federal authority may
eventually reach.

---

### What the study says, and what it leaves open

**1. Federal confirmation of the data center link.** The Department of Energy
now states that load growth, led by data centers, is the principal driver of
the country's transmission needs. The study's data-center box is on p. 80.

**2. The bill for all of this is unassigned.** The study identifies *need* —
it is silent on *who pays*. Transmission costs flow into the delivery
portion of every electric bill by default, and utilities earn a regulated
return on every mile they build (which is one reason incumbents built 98%
of it). Without state large-load tariffs and cost-causation rules, a
buildout justified by data-center demand lands on households. That question
is decided at state PUCs.

**3. Nobody actually knows how much of this demand is real.** FERC's own
projection spans **13 to 55 GW** by 2030 — the top of the range is four
times the bottom. Speculative and duplicate interconnection requests
("phantom load") are inflating forecasts everywhere. If lines get built for
load that never materializes, ratepayers hold the bag for decades. Load
commitments, minimum-take contracts, and developer-funded upgrades *before*
construction are the mechanisms that put that risk on the party creating it.

**4. The cheapest fix is flexibility, not always wire.** The study notes
most congestion costs pile up in just **5% of hours** — the same peak hours
when data centers could curtail. That finding lines up almost exactly with
what Duke University's Nicholas Institute published in February 2025:
[*Curtailment-Enabled Headroom*](https://nicholasinstitute.duke.edu/publications/curtailment-enabled-headroom-how-flexible-large-loads-can-accelerate-decarbonization),
led by Tyler Norris, found the **existing** grid could absorb **up to 98 GW**
of new large load if that load agreed to curtail just **0.5% of annual hours
— roughly 44 hours a year** — avoiding **\\$150 billion or more** in new
power plants and transmission lines. DOE says congestion concentrates in 5%
of hours; Duke says you only need the flexible loads to stand down in 0.5%
of them. Texas already wrote a version of this into law (SB 6: ERCOT can
curtail large loads in emergencies). Flexible-load agreements and
grid-enhancing technologies are the alternative to billion-dollar buildouts
that peak-shave for a handful of hours a year. *(We break down the Duke numbers — and the SLA and rate-design
reasons operators resist them — in* **"Why Your Electric Bill Is Going Up —
and What Data Centers Have to Do With It"** *elsewhere on this blog, and on the* [bills page](/bills)*.)*

---

### The tribal-lands finding everyone will skip

One section deserves more attention than it will get: **2.3% of the
nation's transmission miles cross Tribal lands**, and over 1,000
high-voltage substations sit on or near them — 919 in SPP South alone.
Yet Navajo Nation and Hopi Tribe homes still lack electricity, and DOE's
Office of Indian Energy found energy costs consume a **28.3% larger share
of income** for households on Indian land than elsewhere. Infrastructure
that crosses a community without serving it is the oldest story in
energy — and it's a preview of what data-center-driven buildout does
wherever the benefits and burdens land on different people.

---

### What to watch

The 60-day public comment window on the draft closes **September 7, 2026**
(details on [DOE's Needs Study page](https://www.energy.gov/oe/national-transmission-needs-study)).
The final study feeds DOE's corridor designations, and transmission costs
are assigned in state rate cases, not zoning hearings.

*Sources: [DOE 2026 National Transmission Needs Study — Draft for
Consultation and Public Comment](https://www.energy.gov/oe/national-transmission-needs-study),
July 2026; Norris, T. et al., [*Curtailment-Enabled Headroom: How Flexible
Large Loads Can Accelerate Decarbonization*](https://nicholasinstitute.duke.edu/publications/curtailment-enabled-headroom-how-flexible-large-loads-can-accelerate-decarbonization),
Nicholas Institute for Energy, Environment & Sustainability, Duke University,
February 2025.*
""",
    },
    # ── BNEF 194 GW forecast ─────────────────────────────────────────────
    {
        "id": "bnef-194gw-forecast-2026",
        "art": "forecast",
        "section": "stories",
        "title": "One in Five Electrons: BNEF Says Data Centers Will Consume 20% of U.S. Power by 2035",
        "seo_title": "BNEF: data centers to use 20% of US power by 2035",
        "date": _dt.date(2026, 7, 21),
        "author": "GridWatch AI",
        "tags": ["BNEF", "grid demand", "forecast", "gas generation", "capex",
                 "PJM", "ERCOT", "rates", "community impact"],
        "summary": (
            "BloombergNEF just raised its U.S. data-center power forecast by 83% — "
            "to 194 GW by 2035 — meaning one out of every five units of electricity"
            " generated in the country would flow to a data center. With "
            "hyperscalers on track to spend \\$700 billion this year and 124 GW of "
            "on-site gas plants in the pipeline, the U.S. energy system is being "
            "reshaped in real time."
        ),
        "body": """\
On July 21, [BloombergNEF released an updated forecast](https://www.latitudemedia.com/news/bnef-nearly-doubled-its-forecast-for-us-data-center-power-demand/)
showing that U.S. data centers are now projected to reach **194 gigawatts**
of power demand by 2035 — an **83% increase** from BNEF's own December 2025 estimate
of 106 GW.

To put that in perspective: 194 GW is roughly the output of **194 traditional nuclear
reactors**. BNEF analyst Lloyd Arnold framed it bluntly:
*"Every coal plant, every gas plant, every solar farm in the US — one unit of energy
out of five generated by them is going to data centers."*

---

### The numbers at a glance

| Metric | Value |
|--------|-------|
| Projected U.S. data-center capacity, 2035 | **194 GW** |
| Share of U.S. electricity consumption, 2035 | **\\~20%** (up from **5.9%** today) |
| Share of U.S. electricity consumption, 2030 | **\\~12%** |
| Hyperscaler capex this year (Moody's) | **\\~\\$700 billion** |
| Announced on-site gas generation | **124 GW** |
| Annual record for grid-connected DC capacity | **7.1 GW** in a single year |

This isn't an outlier projection. Every major forecaster has revised upward in the
same direction: EPRI more than **doubled** its 2024 estimate; S&P **increased its
forecast by more than a third** between October and April. The trend line only bends
one way.

---

### Where the load lands — PJM and ERCOT in the crosshairs

The national average masks extreme regional concentration. According to
[TechCrunch's analysis](https://techcrunch.com/2026/07/21/data-centers-expected-to-use-4x-more-electricity-by-2035/)
of the BNEF data:

- **PJM Interconnection** (Virginia through Illinois) will dedicate **34%** of its
  electricity to data centers — more than one in three electrons.
- **ERCOT** (most of Texas) will allocate **22%** of generating capacity to data
  centers.

These are the two grids that already serve the largest concentration of data centers
in the country. Virginia's "Data Center Alley" and the Texas permitting pipeline are
not hypothetical — they are *existing* load on grids where capacity constraints are
already driving up prices.

How much? PJM electricity prices **rose 76%** over the past year, and data centers
represented **38%** of charges in PJM's most recent capacity auction. That cost flows
directly to every residential and commercial ratepayer on the system.

---

### The gas rush: 124 GW of on-site generation

Unable to wait in grid interconnection queues that stretch **five years or longer**,
developers are building their own power plants. BNEF now tracks **124 GW** of announced
on-site gas generation capacity — nearly two-thirds of the total 2035 data-center
forecast.

The model is straightforward: install gas turbines or reciprocating engines on the data
center campus, bypass the grid entirely, and begin operations years before a
transmission interconnection would be approved. Only one fully off-grid facility is
currently operational — SpaceX's **Colossus 2** in Memphis — but the pipeline is
enormous.

On-site gas generation raises a distinct set of issues:

- **Air quality:** These are industrial combustion facilities sited next to (or inside)
  data-center campuses, often in areas zoned for commercial or light-industrial use,
  and they need their own emissions permits and monitoring.
- **Water:** Gas-fired generation requires cooling, which can draw on the same water
  source as the data center's cooling system.
- **Stranded assets:** If grid interconnection eventually arrives, or if clean-energy
  mandates tighten, these gas plants could become stranded infrastructure, which
  raises the question of who pays for decommissioning.
- **Climate commitments:** Every hyperscaler has a net-zero or carbon-free energy
  target. Building 124 GW of new gas capacity is difficult to reconcile with those
  pledges.

Mark Daly, BNEF's head of technology and innovation,
[acknowledged the execution risk](https://finance.yahoo.com/technology/ai/articles/data-centers-track-suck-fifth-110000467.html):
the majority of new projects involve **first-time developers** who lack experience in
financing, land acquisition, power procurement, and offtake agreements. Construction
barriers include intense competition for labor and equipment, political opposition, and
persistent interconnection delays.

---

### \\$700 billion in one year

The supply of capital is not in question. Moody's Ratings reports that the six largest
U.S. hyperscalers — Microsoft, Meta, Amazon, Alphabet, Oracle, and Apple — are on track
to spend approximately **\\$700 billion in capital expenditure this year**, nearly
**six times** 2022 levels. Over the next five years, cumulative spending is expected to
exceed **\\$3 trillion**.

Roughly **75%** of that capex — about **\\$450 billion** — is directly tied to AI
infrastructure: GPUs, specialized chips, data centers, and supporting equipment.

This is the most capital-intensive industrial buildout since the interstate highway
system. The difference is that highways were publicly planned and publicly funded.
Data centers are privately financed but impose public costs — on grids, water systems,
land markets, and municipal services.

---

### The 19 GW gap

Even with 124 GW of on-site gas in the pipeline, BNEF's base-case scenario projects a
**19 GW shortfall** by 2035 — demand that neither the grid nor behind-the-meter
generation can serve in time. That gap is larger than the entire generating capacity of
many U.S. states.

What fills it? The honest answer is: nobody knows yet. Nuclear (including SMRs) is
pre-commercial at data-center scale. Utility-scale renewables face their own
interconnection queues. Demand-side efficiency gains from more efficient AI chips are
real but historically get consumed by increased usage (Jevons paradox).

The most likely near-term outcome is **grid strain and price increases** in the regions
where data centers concentrate — which is why the PJM and ERCOT numbers above matter
so much for ratepayers.

---

### What the forecast changes

The forecast shifts several arguments in local and state proceedings:

1. **Data centers are no longer marginal load.** At 20% of national
   electricity and 34% in PJM, data centers are the dominant new demand
   source. A developer framing a facility as insignificant to the grid is
   contradicted by its own industry's forecasts.

2. **On-site gas plants are power plants.** A data center with its own gas
   turbines is an industrial generating facility, and how it is classified
   determines what environmental review, air-quality permitting, and public
   notice it gets.

3. **Rate impact is the central cost question.** With PJM capacity prices
   already reflecting data-center demand, each new large-load interconnection
   raises the question of who pays.

15 state legislatures have already considered temporary development bans. New York
enacted the first statewide moratorium.
""",
    },
    # ── Amazon site-selection interview ───────────────────────────────────
    {
        "id": "amazon-oyer-site-selection-2026",
        "art": "grid",
        "section": "stories",
        "title": "Amazon Says It Picks Sites Where the Grid Needs Help. Here's What Communities Should Hear.",
        "seo_title": "Amazon's site-selection pitch: what communities should hear",
        "date": _dt.date(2026, 7, 20),
        "author": "GridWatch AI",
        "tags": ["Amazon", "AWS", "site selection", "water", "nuclear", "rates", "hyperscaler", "analysis"],
        "summary": (
            "In a Latitude Media interview, Amazon's energy chief laid out a "
            "sophisticated site-selection strategy — picking locations where new "
            "load 'benefits the grid,' pledging full cost coverage, and touting a "
            "52% water-efficiency gain. The claims are worth understanding, because"
            " the same approach is being pitched to other towns."
        ),
        "body": """\
A [Latitude Media interview published July 17](https://www.latitudemedia.com/news/inside-amazons-approach-to-data-center-sustainability-a-conversation-with-brandon-oyer/)
gives an unusually detailed look at how Amazon thinks about where to build data centers.
**Brandon Oyer**, who leads energy and water strategy for AWS, describes a site-selection
philosophy that has evolved from "where can we plug in renewables?" to **"where does the
grid actually need us?"** — a framing that, if taken at face value, turns the developer
from a burden on the grid into a benefactor.

The interview is worth reading in full, because these claims are the core of
Amazon's case for new sites. Here's what was said, what checks out, and what's
missing.

---

### The site-selection thesis: "go where the grid benefits"

Oyer says Amazon invested in **transmission-system modeling experts with 20+ years
of experience** and shifted its strategy from finding spots to connect renewables to
analyzing where additional grid load would prove most beneficial. This approach, he
says, led to data center developments in **Jackson, Mississippi** and **South Bend,
Indiana**.

**What this means in practice:** Amazon is choosing locations where utilities have
excess capacity or aging infrastructure that needs investment to justify upgrades.
From the grid operator's perspective, a large anchor tenant *can* accelerate
infrastructure modernization that benefits everyone. From the community's perspective,
the question is whether that benefit is contractually guaranteed or just implied.

**The distinction:** "Beneficial to the grid" and "beneficial to residents"
are not the same thing. A utility that gains a 200 MW anchor customer may improve
system economics while still socializing transmission costs. The interview does
not say whether the rate benefit is written into a contract or tariff.

---

### The rate-protection claims

This is the most consequential section for communities. Oyer makes three specific
claims:

1. **Amazon covers the full cost** of electricity consumption and infrastructure
   improvements — transmission lines, substations, grid upgrades — **without passing
   expenses to other ratepayers.**

2. **Amazon signed the White House Ratepayer Protection Pledge** (March 2026),
   committing to fully cover AI data center electricity production costs.

3. **Evidence from two states:**
   - **Indiana:** Utility Indiana Michigan Power announced **customer base rate
     reductions** due to revenue from large customers like Amazon.
   - **Mississippi:** Entergy announced plans for an additional **\\$300 million in
     grid improvements at no cost to customers**, expected to reduce power outages
     by half within five years.

**What checks out:** The White House pledge is real and public. Rate reductions in
Indiana Michigan Power's territory have been reported. Entergy's Mississippi grid
investment has been announced.

**What's missing:** These are developer-sourced claims presented without independent
utility or regulatory confirmation. The critical distinction — which the interview
doesn't address — is between **direct** costs (the data center's own interconnection
and consumption) and **indirect, system-wide** costs (capacity-market impacts,
transmission overbuild, peak-load socialization). As we detailed in our
[utility-bill explainer](/blog/utility-bill-explainer-2026), PJM's independent market monitor found data centers were
responsible for **63% of an 833% capacity-price increase** — even though each
individual facility paid its direct costs in full.

A data center can simultaneously (a) pay more than its direct cost-to-serve and
(b) drive up system-wide capacity costs that land on everyone else's bill. Amazon's
claims address (a). Residential bills reflect (b).

Utility testimony filed with the state commission confirming that a facility's load
will not increase residential capacity charges would make the claim testable and
auditable. The interview cites none.

---

### The clean-energy portfolio

Oyer cites Amazon's carbon-free energy portfolio:

- **700+ projects globally**
- **42 gigawatts** of capacity
- Enough to power **12.1 million U.S. homes**

These are large numbers. They represent **contracted or announced** capacity — not
necessarily operational generation at the time and place the data center is consuming
power. The distinction between a Power Purchase Agreement signed today and electrons
flowing to a facility tomorrow is one the industry routinely elides.

Amazon also touts its **\\$500 million investment in X-energy** for small modular
reactors (SMRs), starting at **80 MW** per unit, partnered with **Energy Northwest**
for offtake commitments. Oyer frames this as potentially establishing an industry
model for nuclear deployment without ratepayer financial risk.

**Note:** SMRs remain pre-commercial. No SMR has delivered power to a U.S.
data center. The X-energy investment is a bet on future technology, not a
current-state energy source; a facility described as nuclear-powered would run on
other sources until SMRs are operating.

---

### The water claims — and what "water positive" means

The water section contains the most specific operational data:

- **52% improvement in water use effectiveness** between 2021 and 2025
- **75% toward water-positive status by 2030**
- **Project Rainier** in Northern Indiana: a **2.2 GW campus** that requires water
  cooling for only **2–3% of the year**, relying on outside air for **97–98%**

Regional water replenishment projects cited:

| Region | Investment | Claimed impact |
|--------|-----------|----------------|
| Mississippi | Precision irrigation tech | Reduce ag water withdrawals by **150M gallons/year** |
| Mexico | Infrastructure repair | Replenish **2.5B liters/year** |
| Oregon | \\$235M surface water supply | Amazon uses **5%** of capacity; **95%** serves region |

Amazon also says it prioritizes switching from potable to recycled water (treated
sewage) where possible.

**What's credible:** Cold-climate and arid-climate designs genuinely differ in water
intensity. A facility in Northern Indiana *will* use less evaporative cooling than one
in Phoenix. The 52% WUE improvement is plausible given the industry trend toward
air-cooled and hybrid designs.

**What's missing:** "Water positive" is a corporate-defined metric, not a regulatory
standard. It typically means the company funds water-replenishment projects *somewhere*
that offset the volume consumed *somewhere else*. An irrigation project in Mississippi
does not refill a drawn-down aquifer elsewhere. The relevant measure is always local:
the net water impact on a given watershed, aquifer, or municipal supply. The interview
gives global figures, not facility-level water use (gallons per day, source, and
discharge).

---

### The missing voices

The most important thing about this interview is what it *doesn't* contain: no
critical questions, no independent verification, and no community voices offering
counterpoints. This is Amazon's narrative, presented on Amazon's terms.

That's not a criticism of the journalism; corporate profile interviews serve a
purpose. But the format amounts to a site-selection pitch.

Oyer's closing line captures the tone: *"From the top of Amazon leadership, all the
way to the people who are building and monitoring our substations, we're all aligned
on the mission: build responsibly, build economically, and strive to be the most
responsible partner."*

That's a corporate value statement, not a contractual commitment.
""",
    },
    # ── Port Washington / Stargate land rush ────────────────────────────────
    {
        "id": "port-washington-stargate-land-rush-2026",
        "art": "land",
        "section": "stories",
        "title": "A \\$15B Data Center Made Wisconsin Farmers Millionaires — and the Same Playbook Is Headed for 10 More Markets",
        "seo_title": "Port Washington's $15B land rush: the data center playbook",
        "date": _dt.date(2026, 7, 18),
        "author": "GridWatch AI",
        "tags": ["Wisconsin", "Stargate", "emerging markets", "site selection", "eminent domain", "land value", "OpenAI", "Oracle", "case study"],
        "summary": (
            "In Port Washington, Vantage's \\$15B OpenAI–Oracle Stargate campus turned "
            "farmland into a lottery ticket — some sellers cleared millions, some wish "
            "they'd held out, and the neighbors who didn't sell face eminent domain. "
            "It's also a preview: the same power-first, low-opposition playbook is now "
            "spreading to 10 emerging markets, from Reno to Tulsa to New Mexico's "
            "\\$165B Stargate site."
        ),
        "body": """\
An [Inc. story this month](https://www.inc.com/georgia-fearn/15-billion-data-center-made-wisconsin-farmers-millionaires-some-wish-they-held-out/91373128)
put a human face on a number we track constantly: what a megawatt of AI infrastructure
is actually worth to the developer — and how little of that value the first sellers
tend to capture.

The setting is **Port Washington, Wisconsin**, a town of about 12,000 on Lake Michigan
in Ozaukee County. There, **Vantage Data Centers** is building the **"Lighthouse"
campus** — a **\\$15 billion-plus** development that is part of the **OpenAI–Oracle
Stargate** buildout. It sits on roughly **672 acres of former farmland** about a mile
inland from the lake, and is slated for completion around **2028**.

For the farmers who sold, the offer was life-changing. For the neighbors who didn't,
the same project is arriving as a condemnation notice.

### The quiet land rush

The land didn't change hands in one splashy announcement. Developers assembled it the
way they usually do — quietly, parcel by parcel, often through blandly-named LLCs so no
single seller could see the full picture. By the time the scale was public, buyers had
reportedly spent **\\$125 million-plus** assembling **more than 1,500 acres** in and
around Port Washington. One parcel alone
[sold for \\$9.3 million](https://biztimes.com/port-washington-land-sold-to-data-center-developer-for-9-3-million/).

The per-acre math is what turned heads. Prime Wisconsin cropland typically trades around
**\\$5,000–\\$10,000 an acre**. Sellers here were reportedly offered **as much as
\\$120,000 an acre** — more than ten times agricultural value. That's how a working
farm becomes a seven-figure check.

### Why some wish they'd held out

Here's the part the headline captures: *some sellers wish they'd held out.* That regret
isn't irrational — it's the predictable result of an **information asymmetry**.

The first sellers to sign were negotiating against a developer that knew exactly
how many acres it needed, how the parcels fit together, and what the whole campus
was worth. The sellers knew none of that. Early sellers priced their land against
*farmland* comps. The developer priced it against a **\\$15 billion campus** that
couldn't be built without it. Sellers who held their ground longer, or whose parcel
turned out to be a must-have for the site plan, generally did better than the
neighbors who took the first offer.

The developer's walk-away price and the sellers' were wildly different numbers,
**and only one side knew both.**

### The neighbors who didn't win the lottery

Selling was the good outcome. The harder story belongs to the residents who
**didn't** sell — and are being pulled into the project anyway.

Powering the campus requires up to **~900 MW** of electricity, which means new
high-voltage **transmission lines and substations**. Those lines have to cross private
property that was never for sale. The **American Transmission Company** can acquire the
easements it needs through **condemnation — eminent domain** — the government's power to
force a sale for "public use." Some property owners, including
[Wisconsin artist Tom Uttech](https://abcnews.com/US/600-acre-ai-data-center-cost-wisconsin-residents/story?id=130153006),
are working with legal organizations to fight it.

Sit with the asymmetry: the farmer who sold got \\$120,000 an acre. The neighbor whose
land is taken for the wires that feed the same campus gets an **easement valuation** —
and no windfall. Same project. Opposite ends of the leverage curve.

### What the town was promised

Vantage's public case for the project is the familiar mix of jobs and growth:
**1,000+ long-term jobs**, an estimated **\\$2.7 billion** contribution to Wisconsin's
GDP, and roughly **\\$175 million** toward local power, water, and transport upgrades.
The company also says a majority of the campus's power will come from zero-emission
resources.

Those are the developer's projections, not settled facts. The jobs figure in
particular tends to shrink between the press release and the finished, largely-automated
building (a **200 MW data center typically employs 50–150 people** once operational, as
we detail in the ERCOT and moratorium pieces below).

### Port Washington isn't an outlier — it's the template

The reason this story matters beyond one Wisconsin town: the same playbook is being run
in dozens of places at once. A [CommercialSearch survey of emerging data-center markets](https://www.commercialsearch.com/news/10-emerging-data-center-markets-to-watch/)
(July 2026) makes the pattern explicit — site selection has flipped from *network
connectivity* toward **power availability, cheap land, and "minimal permitting
obstacles."** In plain terms, developers are looking for what Port Washington
offered: large rural parcels, an accommodating grid, and little organized opposition.

Two of these campuses are literally the **same OpenAI–Oracle Stargate program** as
Wisconsin's — Port Washington in the Midwest, and **Project Jupiter**, a **\\$165 billion**
hyperscale facility with Oracle as anchor tenant, in New Mexico's borderplex. This isn't
ten unrelated projects. It's one buildout, spreading.

Here are the ten markets on the watch list — and the friction already surfacing in them:

| Market | Why it's on the list | Marquee project(s) | Community friction so far |
|--------|----------------------|--------------------|---------------------------|
| **San Antonio / Austin, TX** | Fastest-growing US hub, ~50 facilities | CloudBurst 1.2 GW (\\$14.5B); Microsoft \\$1.5B | Water-supply scrutiny |
| **West Texas** | Off-grid gas + solar, cheap land | GW Ranch 7.65 GW (largest permitted); Meta El Paso \\$10B | Air permits for on-site gas |
| **Columbus, OH** | Sales-tax exemption, fast permits | Meta & EdgeConneX, New Albany | Rate-impact questions |
| **Reno, NV** | Silicon Valley overflow, no corp. tax | Vantage \\$3B / 224 MW; Switch 650 MW | Growth-pace concerns |
| **Kansas City, MO** | Fiber crossroads | Google "Project Kestrel" \\$100B; Meta \\$1B | Moratorium debates; proof-of-power zoning |
| **Salt Lake City, UT** | "Silicon Slopes," cold-air cooling | Stratos 7.5 GW | Pushback cut Stratos by 19,000+ acres; Great Salt Lake water |
| **Memphis, TN** | "Digital Delta" fiber + aquifer | xAI Colossus ~2 GW; Google \\$1B (W. Memphis) | Water + air-quality fights |
| **Omaha, NE** | Tier-2 as Northern Virginia maxes out | Google; Meta Sarpy County | Incentive scrutiny |
| **Albuquerque, NM** | Phoenix / Dallas alternative | Project Jupiter \\$165B (OpenAI Stargate) | Neighboring-county moratoriums; groundwater |
| **Tulsa, OK** | Cheap renewable power, big parcels | Meta "Anthem" \\$1B; Beale "Clydesdale" \\$3B | Moratorium (Meta exempted) |

Look at the last column. In **at least half** of these "emerging" markets — Kansas City,
Salt Lake, Albuquerque, Tulsa, Omaha — organized opposition, moratoriums, or new zoning
guardrails *already exist*, sometimes before ground is broken. The pattern we flagged in
our Morgan Stanley analysis holds: the capital follows the path of least resistance —
and the resistance is learning to get there first.

### A contrasting case in Pennsylvania

In **Salem Township, Pennsylvania, 96 landowners pooled ~1,700 acres and sold
together** to QTS (a Blackstone company) for **\\$586 million**, about **\\$330,000
an acre**, and a second neighborhood bloc has since lined up a ~\\$1.2 billion
follow-on. It is the same AI land rush as Wisconsin, with the opposite result for
sellers, who negotiated as one group rather than parcel by parcel.

### The bottom line

The Port Washington story gets told as a feel-good windfall — farmers made
millionaires overnight. That's true, and it's also the smaller half of the story. The
full version is about **who had the information and who didn't**: a developer that knew
the campus was worth \\$15 billion, sellers who priced against soybeans, and neighbors
who get the wires but not the check.
""",
    },
    # ── Morgan Stanley opposition analysis ──────────────────────────────────
    {
        "id": "morgan-stanley-opposition-bottleneck-2026",
        "art": "community",
        "section": "stories",
        "title": "Morgan Stanley Says Community Opposition Is the Biggest Threat to the Data Center Buildout. Are They Right?",
        "seo_title": "Morgan Stanley calls opposition the top data center risk",
        "date": _dt.date(2026, 7, 15),
        "author": "GridWatch AI",
        "tags": ["Wall Street", "community opposition", "moratorium", "investment", "analysis"],
        "summary": (
            "Morgan Stanley warns that \\$156B in data center projects were canceled or "
            "delayed in 2025, with another \\$130B disrupted in Q1 2026 — driven by "
            "community resistance. We checked their thesis against our data."
        ),
        "body": """\
Morgan Stanley published an analyst note this week warning that community opposition
has become the single biggest bottleneck for AI data center expansion. Their numbers
are stark: **\\$156 billion** in data center projects were canceled or delayed during
2025, with another **\\$130 billion** disrupted in Q1 2026 alone.

We ran their thesis against everything we track. Here's where they're right and where
they're incomplete.

### The moratorium wave is real — and accelerating

Morgan Stanley cites Morning Consult survey data showing roughly **50% of Americans**
believe data centers will negatively impact electricity prices and the grid, with
**45%** worried about water costs and environmental damage. That's not fringe
sentiment. That's mainstream.

Our moratorium tracker tells the same story from the policy side. We now count
**50+ localities and four states** that have enacted, proposed, or considered data
center moratoriums or outright bans:

- **North Carolina** alone has 14+ local bans or moratoriums — from Brevard to
  Boone to Apex — plus proposed actions in Charlotte (deadlocked 5–5), Durham,
  and Fayetteville
- **New York** enacted the nation's first statewide moratorium (EO 62, July 2026)
  — a one-year freeze on facilities over 50 MW
- Cities as diverse as **Denver, Minneapolis, Baltimore, Reno, and Seattle** have
  enacted or proposed restrictions
- Even in developer-friendly states, individual counties are pushing back —
  **Hill County, TX** enacted a moratorium and is now being sued by the developer

A year ago, opposition was scattered. Today it's a coordinated national movement
with its own advocacy infrastructure.

### The dollar figures add up

Morgan Stanley's \\$156B disruption figure sounds enormous until you look at the
pipeline. Our mega-projects tracker alone shows **\\$300 billion+** in announced
hyperscale investment currently under construction:

| Project | Company | Investment | Capacity |
|---------|---------|-----------|----------|
| Stargate | OpenAI / Oracle / SoftBank | \\$100B+ | 1+ GW |
| West Texas campus | Google | \\$40B | Multi-GW |
| Meta Hyperion | Meta / Blue Owl | \\$27B | 2–5 GW |
| Vantage Frontier | Vantage | \\$25B | 1.4 GW |
| AWS Mississippi | Amazon | \\$25B | Multi-site |
| xAI Colossus | xAI | \\$20B | ~2 GW |

If even half this pipeline faces permitting delays, grid interconnection queues,
or community opposition, \\$156B in disruption is entirely plausible. These aren't
small-business permits being held up — each project represents a multi-year,
multi-gigawatt commitment that touches land use, water rights, grid capacity,
and ratepayer impacts.

### Where Morgan Stanley is right

**Opposition is a material constraint.** This is no longer a risk factor buried
in an S-1 filing. When 50% of the public thinks data centers will raise their
electric bills — and the PJM capacity auction just proved them right with an
833% price jump — the political environment for permitting has fundamentally
changed.

**On-site power is an obvious hedge.** Morgan Stanley identifies Bloom Energy,
Solaris Energy Infrastructure, and Innio as beneficiaries, and the logic is
sound. Behind-the-meter gas turbines and fuel cells let developers sidestep
both the grid interconnection queue and the community argument that "this
facility will raise my electric bill." If you can't connect to the grid, bring
your own.

**Data center REITs are somewhat insulated.** Digital Realty and peers operate
smaller, urban-edge facilities that draw less community ire than a 500 MW
hyperscale campus in a rural county. Morgan Stanley is right that the
opposition movement is primarily targeting hyperscale, not colo.

### Where they're incomplete

Morgan Stanley frames community opposition primarily as a **risk to total
investment** — implying the buildout might shrink. Our data suggests something
different: it's a **geographic reshuffling**, not a demand reduction.

Look at where the mega-projects are actually being built: Abilene, TX.
Richland Parish, LA. Shackelford County, TX. Northern Indiana. Rural
Mississippi. These are locations chosen specifically for low population
density, cheap land, available power, and — crucially — minimal organized
opposition.

Northern Virginia (Ashburn) has **4,900 MW operational** with **12,200 MW**
more in the pipeline. But new hyperscale capacity is increasingly fleeing
to places where the planning commission has three members, not thirty
concerned residents.

The capital isn't disappearing. It's following the path of least resistance
— literally.

### What it means for communities

**1. Opposition is now a priced risk.** Morgan Stanley just told its institutional
clients that community opposition is the #1 risk to a \\$500 billion capital cycle.

**2. Developers are moving fast.** Developers are racing to lock in sites before the
opposition movement matures further, and community benefit agreements are typically
negotiated before the permit vote, not after.

**3. Restrictions displace projects.** If a state enacts restrictions (as New York
just did), neighboring states without them may see an influx.

**4. "Canceled" doesn't always mean canceled.** Some of the \\$156B in
"disrupted" projects will resurface in new jurisdictions with new LLCs and
new permitting applications. Our **Operators** registry lists the LLCs that
hyperscalers use, linking new filings to their parent companies.

### The bottom line

Is Morgan Stanley right? **Mostly, yes.** Community opposition is a real,
material constraint on the data center buildout — and the financial markets
are finally pricing it in.

The deeper story is one they don't fully tell: the opposition isn't stopping
the buildout so much as changing its terms. New York's \\$1M/MW community benefit
benchmark, the proliferating moratoriums, and the 50% public concern numbers all
shift more of the cost, and more of the decision, toward the places where projects
land.

The question isn't whether the data centers get built, but on what terms.
""",
    },
    # ── NY Moratorium ───────────────────────────────────────────────────────
    {
        "id": "ny-moratorium-eo62-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "New York Just Changed the Game: What EO 62 Means for Every Community Fighting a Data Center",
        "seo_title": "New York EO 62: what it means for data center fights",
        "date": _dt.date(2026, 7, 15),
        "author": "GridWatch AI",
        "tags": ["moratorium", "New York", "policy", "EO 62", "community benefits", "breaking"],
        "summary": (
            "Governor Hochul signed the nation's first statewide data center moratorium "
            "on July 14 — a 1-year pause on 50+ MW facilities that sets a precedent for "
            "community negotiating power nationwide."
        ),
        "body": """\
On July 14, 2026, Governor Kathy Hochul signed Executive Order 62, making New York
the first state in the nation to impose a moratorium on new hyperscale data centers.
The order pauses state environmental permits for any facility drawing 50 megawatts or
more — effectively freezing the pipeline of large AI and cloud campuses for up to one
year.

This isn't a symbolic gesture. It's a structural shift in how states can respond to
the data center buildout.

### What the order actually does

**Permit freeze.** The Department of Environmental Conservation will not issue
discretionary permits for large data centers that haven't already been deemed complete.
Projects already in the approval pipeline with complete applications are grandfathered.

**Environmental standards.** The Department of Public Service will develop a Generic
Environmental Impact Statement (GEIS) — a uniform framework for evaluating a data
center's effect on energy demand, water use, water quality, and air quality. This
replaces the current ad hoc, project-by-project review.

**Community Investment Framework.** Within 60 days, Empire State Development must
publish a template that gives towns and counties a standardized playbook for
negotiating with developers. The preliminary recommendation is striking: **\\$1 million
per megawatt** as a starting point for developer contributions. A 200 MW facility
would begin negotiations at \\$200 million in community benefits.

**Labor standards.** Data center construction projects will face prevailing wage
requirements, project labor agreements, local hiring targets, and apprenticeship
mandates.

**Grid and ratepayer protection.** Hochul is separately pursuing a Grid Acceleration
Fund that would require data centers to pay into the state's aging power
infrastructure, and legislation to repeal sales tax exemptions that large facilities
currently enjoy.

### Why it happened

The numbers explain the urgency. As of May 2026, nearly **12 gigawatts** of proposed
data center demand was sitting in NYISO's interconnection queue — more than 8 GW
added during 2025 alone. For context, 12 GW is roughly equivalent to the output of
12 nuclear power plants.

Hochul framed the order as protecting New Yorkers from rising electricity bills,
strained water supplies, and a grid that wasn't built for this kind of load growth.
The political backdrop matters too: communities across upstate New York — from the
Hudson Valley to the Finger Lakes — had been pushing back against proposed campuses,
and several local moratoriums were already in place (Lysander, Perth, St. Lawrence
County).

### What it means beyond New York

EO 62 changes the landscape outside the state as well:

**1. The \\$1M/MW benchmark is now public.** Before this, there was no published
state benchmark for these negotiations. New York's figure gives planning boards
elsewhere a public reference point for what a megawatt of data center capacity is
worth to the developer.

**2. The GEIS model is replicable.** Other states can adopt the same uniform
environmental review framework instead of letting each project define its own
scope of impact.

**3. Developers may route around.** Proposals could shift toward states without
moratoriums or strong environmental review.

**4. The moratorium is temporary.** One year. The real legacy is the regulatory
framework that comes out of it — the standards, the community benefit formula, and
the environmental review process. Watch what New York builds during this pause.

The full text of the order is available from the governor's office:
[EO 62 text](https://www.governor.ny.gov/executive-order/no-62-establishing-temporary-moratorium-data-centers-new-york-while-state-develops)
""",
    },
    # ── Story 0 ──────────────────────────────────────────────────────────────
    {
        "id": "utility-bill-explainer-2026",
        "art": "bills",
        "section": "stories",
        "title": "Why Your Electric Bill Is Going Up — and What Data Centers Have to Do With It",
        "seo_title": "Why your electric bill is going up: data centers' role",
        "date": _dt.date(2026, 7, 12),
        "author": "GridWatch AI",
        "tags": ["utility bills", "capacity markets", "PJM", "demand response", "research", "explainer"],
        "summary": (
            "Capacity charges, peak load auctions, and the coincident-peak trap: a "
            "plain-language guide to the parts of your electric bill you've never heard "
            "of — and why data center growth is making them explode."
        ),
        "body": """\
If your electricity bill has been climbing and you can't figure out why — you're
not using more power, you haven't added appliances — the answer is probably hiding
in a line item you've never looked at.

It's not the kilowatt-hours. It's the **capacity charges**.

### The part of your bill nobody explains

Most people think of electricity as a single rate: use more, pay more. In reality,
your bill has three major components, and the one growing fastest is the one almost
nobody understands:

| Component | What it pays for | Typical share | Growing? |
|-----------|-----------------|---------------|----------|
| **Energy charges** | The actual electricity you consumed (kWh) | 40–60% | Slowly |
| **Capacity charges** | Keeping enough power plants *available* to meet the highest hour of demand all year | 15–30% | **Fast** |
| **Transmission & distribution** | Wires, substations, and poles to move power from plant to home | 20–30% | Moderately |

The energy charge is intuitive — run the AC more, pay more. But capacity charges
are different. You pay them whether you use the power or not, because the grid must
maintain enough generation to handle the *worst-case peak* — even if that peak lasts
only a few hours each summer.

Think of it like a fire department: your taxes pay for fire stations that sit idle
most of the year, because they need to be there the one day your house catches fire.
Capacity charges are the grid's fire department. And right now, someone is building
a factory that requires its own fire station — and sending you part of the bill.

### The coincident peak trap

Here's where it gets personal. In most deregulated markets, your capacity charge
isn't based on *your* individual peak usage. It's based on your usage during the
**system coincident peak (CP)** — the single highest-demand hour across the entire
grid that year.

If a new 200 MW data center comes online in your utility's territory and raises the
system peak, *your* capacity allocation goes up even though your behavior didn't
change. The new load raises the waterline, and everyone pays more to keep the system
above it.

This isn't hypothetical. In PJM — the grid operator serving 65 million people across
13 states from New Jersey to Illinois — it just happened:

- The **2025/26 capacity auction** price jumped **833%** — from \\$28.92 to \\$269.92
  per MW-day
- PJM's independent market monitor found data centers were responsible for **63%**
  of that price increase
- **Pepco** customers in Washington D.C. saw bills rise **\\$21/month**, with roughly
  half attributable to capacity costs
- Across the PJM footprint, residential bills increased **\\$15–21/month** from
  capacity charges alone

That's not a rate increase driven by fuel costs, inflation, or your usage. It's a
rate increase driven by someone else's load.

### 44 hours that could save \\$150 billion

In February 2025, researchers at **Duke University's Nicholas Institute for Energy,
Environment & Sustainability** published a study that reframed the entire debate.
Led by Tyler Norris, the analysis introduced a concept called **"curtailment-enabled
headroom"** — how much new load the existing grid can absorb if that load agrees to
briefly reduce consumption during the handful of hours each year when the system is
most stressed.

The findings were striking:

- The existing U.S. grid could absorb **up to 98 GW** of new data center load —
  more than the world's entire current data center fleet
- The required curtailment: just **0.5% of annual hours** — an average of **44 hours
  per year**, with a maximum of 177 hours in the most constrained regions
- Potential avoided infrastructure cost: **\\$150 billion or more** in new power plants
  and transmission lines that wouldn't need to be built
- The curtailment rate is comparable to existing demand response programs that
  industrial customers already participate in

In plain English: if data centers agreed to dim the lights for less than two days a
year — spread across the summer's hottest afternoons — we wouldn't need to build
tens of billions of dollars in new infrastructure, and your capacity charges would
stay flat.

### So why don't they just do it?

This is the question everyone asks, and the answer reveals a structural failure in
how we regulate large electricity consumers.

**1. The costs they impose aren't the costs they pay.**

When a data center raises the system peak, the resulting capacity charges are
socialized across *all* ratepayers. The data center pays its share, but the
*incremental* system-wide cost it imposes — the billions in new capacity procurement
triggered by its load — is spread across millions of customers. There's no price
signal telling the operator: "Your consumption during this hour just cost the grid
\\$50 million in capacity obligations."

Under current rate design, a data center that curtails during peak hours saves almost
nothing on its own bill. The capacity auction was settled months ago; the price is
already set. Curtailment is a cost with no reward.

**2. Uptime SLAs are contractually sacred.**

Cloud and colocation contracts guarantee **99.99–99.999% uptime** — "four nines" to
"five nines." Five-nines means a maximum of **5.26 minutes of total downtime per
year**. The Duke study's 44-hour curtailment, even if it's just a partial load
reduction, would blow through any existing SLA by orders of magnitude.

Renegotiating these contracts means:
- SLA breach penalties (often millions per incident)
- Customer churn risk (if AWS curtails but Azure doesn't, customers switch)
- Insurance and liability exposure (financial, healthcare, and government workloads
  have legal uptime requirements)

Here's the irony: **AI training workloads are actually highly flexible**. A training
run can pause, checkpoint, and resume — it doesn't care about latency or real-time
availability. But operators run training and inference on shared infrastructure and
apply the strictest SLA to everything. Separating these workloads is technically
straightforward but commercially inconvenient.

**3. There's no regulatory mandate.**

Unlike power plants, which must bid into capacity markets and face penalties for
non-performance, **data centers have no obligation to participate in demand response**.
They're classified as ordinary load. They consume what they want, when they want, and
the grid must accommodate them.

Several mechanisms could change this but don't exist at scale:

- **Marginal capacity pricing** — charge new large loads for the *incremental* capacity
  cost they impose, not just the system average. If a 200 MW data center knew it would
  pay the full marginal cost of the capacity auction increase it triggered, curtailment
  would become profitable overnight.
- **Mandatory demand response above a threshold** — require any load above 10 MW to
  participate in curtailment programs, the way generators must participate in capacity
  markets.
- **Differentiated SLAs** — regulatory frameworks that distinguish delay-tolerant
  workloads (AI training, batch processing, backups) from latency-critical ones
  (inference, real-time services), enabling curtailment of the flexible portion without
  touching customer-facing services.

### The research landscape: what we know and what's contested

The Duke study didn't land in a vacuum. A growing body of academic and policy research
is wrestling with the same questions:

**Lawrence Berkeley National Lab (LBNL, Jan 2025)** found U.S. data center electricity
surged from 58 TWh (2014) to 176 TWh (2023) and projects **325–580 TWh by 2028** —
potentially 12% of all U.S. electricity. In July 2024, a voltage fluctuation in
Northern Virginia triggered simultaneous disconnection of 60 data centers, causing a
1,500 MW surplus that required emergency grid adjustments.

**The Harvard Belfer Center (Feb 2026)** called AI-driven load growth a "watershed
moment" for grid planning, noting that traditional forecasting methods are failing
because demand is growing faster than any historical precedent.

**E3, funded by Amazon (Dec 2025)**, studied four Amazon facilities and concluded data
centers generate **\\$3.4 million in surplus revenue** per 100 MW facility — paying more
than their direct cost to serve. This is the industry's primary counterargument to the
"ratepayers are subsidizing data centers" narrative.

**The critical nuance:** both things can be true simultaneously. A data center can pay
more than its direct cost-to-serve while *also* driving up system-wide capacity costs
that are socialized to everyone. E3's facility-level analysis and PJM's system-level
market monitor are measuring different things. The surplus at the meter doesn't capture
the externality at the auction.

**Columbia University (2025)** showed that grid-enhancing technologies (dynamic line
ratings, power flow controllers) could release 20–40% more capacity from existing
transmission — deferring \\$10–30 billion in new construction.

### What would actually fix this?

The research converges on a handful of structural reforms:

1. **Cost-causation rate design** — charge large loads for the capacity and transmission
   costs they *cause*, not the system average. FERC and several state PUCs are
   investigating this, but no major market has implemented it yet.

2. **Mandatory demand response for large loads** — if you consume more than 10 MW, you
   participate in curtailment programs, period. At least five state legislatures
   introduced versions of this in 2026.

3. **Load flexibility contracts** — utilities offer lower rates in exchange for
   contractual curtailment rights during peak hours. Duke Energy and Dominion are
   piloting programs, but participation is voluntary and uptake is low.

4. **Interconnection reform** — FERC Order 2023 is speeding up queue processing and
   requiring deposits to prevent speculative capacity hoarding, but implementation is
   slow.

5. **On-site generation requirements** — require large loads to provide their own
   peaking capacity (batteries, on-site generation) so the grid doesn't have to overbuild
   for them. Proposed in North Carolina, Virginia, and Georgia.

### The bottom line

The Duke University research proves the *technical* solution exists: brief, modest
curtailment — less than two days a year — could avoid tens of billions in new
infrastructure and keep your capacity charges from spiraling. The barrier isn't
engineering. It's a regulatory and commercial framework that lets the largest
electricity consumers externalize their peak-load costs onto everyone else's bill.

Until that framework changes, residential ratepayers bear the cost of keeping the
grid ready for large loads that do not curtail at peak.

> **More:** the [bills page](/bills) breaks down the parts of a residential bill.
""",
    },
    # ── Story 1 ──────────────────────────────────────────────────────────────
    {
        "id": "moratorium-wave-2026",
        "art": "moratorium",
        "section": "stories",
        "title": "The Moratorium Wave: Why 14 States Are Pressing Pause on Data Centers",
        "seo_title": "The moratorium wave: 14 states press pause on data centers",
        "date": _dt.date(2026, 7, 8),
        "author": "GridWatch AI",
        "tags": ["policy", "moratoriums", "zoning", "community"],
        "summary": (
            "From Virginia's Loudoun County to rural Indiana, a rolling wave of moratorium "
            "bills and local zoning freezes is reshaping where the next generation of AI "
            "data centers can be built."
        ),
        "body": """\
In the first half of 2026, at least **14 US states** introduced or enacted legislation
to pause, restrict, or add conditions to new data-center construction. The trend marks
a dramatic shift from just two years ago, when states competed to *attract* hyperscale
campuses with generous tax abatements and expedited permitting.

### What changed?

Three pressure points converged:

1. **Electricity costs.** Dominion Energy's 2025 rate case in Virginia — where data
   centers consume roughly **25% of the state's electricity** — projected residential
   bill increases of 8–12% over five years to fund grid upgrades. Ratepayer groups
   organized, and the General Assembly responded with SB 1291, requiring cost-benefit
   analyses before new special-rate contracts.

2. **Water scarcity.** In Mesa, Arizona, and The Dalles, Oregon, municipal water
   audits revealed that a single hyperscale campus can draw **1–5 million gallons
   per day** for evaporative cooling — the equivalent consumption of a 10,000-home
   subdivision. Drought conditions amplified public anger.

3. **Grid reliability.** PJM Interconnection's 2026 load forecast showed a
   **+32 GW demand surge** by 2030, with 94% attributable to data centers. Reliability
   planners warned that generation retirements and transmission bottlenecks could force
   rolling curtailments if the pipeline isn't managed.

### The policy spectrum

Not every moratorium is the same. Virginia's SB 1291 adds transparency requirements
without banning construction. Indiana's HB 1382 imposes a **two-year freeze** on
projects exceeding 50 MW in counties below a population threshold. Georgia's approach
ties approvals to proof of dedicated renewable generation.

Good Jobs First tracks **37 active bills** across state legislatures. The Rockefeller
Institute notes that many are bipartisan, backed by both fiscal conservatives wary of
subsidies and progressives focused on environmental justice.

### What it means for communities

For towns near proposed sites, a moratorium pauses approvals while local governments
work out community-benefit terms, noise and water-use disclosure rules, and impact
assessments before ground is broken rather than after.

For the industry, it signals that the era of frictionless expansion is over. The
companies that engage early, share operational data transparently, and invest in
genuine community benefit will find smoother paths than those that don't.
""",
    },
    # ── Story 2 ──────────────────────────────────────────────────────────────
    {
        "id": "hidden-water-cost",
        "art": "water",
        "section": "stories",
        "title": "The Hidden Water Cost of Your AI Query: What the Data Actually Shows",
        "seo_title": "The hidden water cost of an AI query: what the data shows",
        "date": _dt.date(2026, 7, 3),
        "author": "GridWatch AI",
        "tags": ["water", "energy", "research", "explainer"],
        "summary": (
            "A single ChatGPT query uses about 18 mL of water — roughly a medicine-cup "
            "pour. Multiply by billions of daily queries and the numbers start to matter, "
            "especially in water-stressed regions."
        ),
        "body": """\
When researchers at UC Riverside published *"Making AI Less Thirsty"* in early 2024,
the headline number — **a 500 mL bottle of water for every 20–50 ChatGPT responses** —
lit up social media. But the discourse quickly split into two camps: alarmists who
extrapolated to apocalyptic shortages, and industry voices who dismissed the figures
as rounding errors compared to agriculture.

The truth, as usual, is in the denominator.

### Where the water goes

Data-center water use has two components:

- **On-site (direct) cooling.** Evaporative cooling towers in hot climates consume
  water directly. Google reported a global average **Water Usage Effectiveness (WUE)**
  of 1.1 L per kWh of IT load in 2024. Microsoft reported 1.8 L/kWh. Meta was lower
  at 0.19 L/kWh, partly because of its colder-climate sites in Luleå and Clonee.

- **Off-site (indirect) water.** Thermoelectric power plants — coal, gas, and nuclear —
  withdraw enormous volumes for steam cooling. When a data center draws from a
  coal-heavy grid, the water embedded in its electricity can **dwarf** the water
  used on-site. The US Geological Survey estimates 1.5–2.0 L/kWh for coal generation.

A full water footprint accounts for both: the operator's on-site water use
(WUE) and the water embedded in the grid mix it draws from.

### Scale matters — but so does location

At the individual level, 18 mL per query is genuinely small. An average American uses
**300 liters per day** on showers, laundry, and irrigation. A hundred AI queries adds
1.8 L — less than a single toilet flush.

But data centers aren't evenly distributed. They cluster in **tax-advantaged, fiber-rich
corridors** — Northern Virginia, Central Texas, Phoenix metro, The Dalles — that don't
always align with water abundance. A campus drawing 3 million gallons per day in Goodyear,
Arizona hits differently than the same facility in upstate New York.

### What the averages leave out

Operator water figures like the WUE numbers above are global averages rather than
facility-level disclosures, so they say little about the draw on a particular aquifer
or river. The indirect water embedded in a campus's electricity is separate from what
it uses on-site, and depends on the regional grid mix.
""",
    },
    # ── Story 3 ──────────────────────────────────────────────────────────────
    {
        "id": "ercot-queue-explainer",
        "art": "queue",
        "section": "stories",
        "title": "233 GW of Demand Is Waiting in Line: Inside ERCOT's Data Center Queue",
        "seo_title": "ERCOT's data center queue: 233 GW waiting in line",
        "date": _dt.date(2026, 6, 25),
        "author": "GridWatch AI",
        "tags": ["grid", "ERCOT", "Texas", "demand", "infrastructure"],
        "summary": (
            "Texas's grid operator has 233 GW of large-load interconnection requests — "
            "roughly three times the state's current peak demand. Most of the queue is "
            "data centers. Here's what it means."
        ),
        "body": """\
If you built every project currently sitting in ERCOT's large-load interconnection
queue, you would need an electric grid **three times the size of Texas's current one**.
That's not going to happen — but the queue tells a revealing story about where AI
infrastructure investment is headed and what it's doing to the grid that serves
30 million Texans.

### The numbers

As of ERCOT's March 2026 TAC report:

| Metric | Value |
|--------|-------|
| Total large-load requests | **233 GW** |
| Data-center share | ~73% (~170 GW) |
| Requests with signed ISAs | ~18 GW |
| Current ERCOT peak demand | ~85 GW |
| Projected 2030 peak (ERCOT) | ~115 GW |

The queue is not a forecast — it's a **wish list**. Many projects will never break
ground. Developers file early to secure their place in line, and attrition rates
historically run 60–70%. But even if only a quarter materializes, that's a 50+ GW
addition on a grid that struggled to keep the lights on during Winter Storm Uri.

### Why Texas?

Three factors make Texas the epicenter of the data-center land rush:

1. **Deregulated market.** ERCOT is the only major US grid that isn't federally
   regulated by FERC, which means faster interconnection timelines and fewer
   transmission cost-allocation disputes.

2. **Cheap land and power.** West Texas wind and solar have pushed wholesale energy
   prices to some of the lowest in the nation — sometimes negative during sunny,
   windy afternoons. Developers can contract for renewable PPAs at \\$20–25/MWh.

3. **No state income tax.** Combined with local Chapter 313 (now Chapter 403)
   property-tax abatements, the effective tax burden on a billion-dollar campus
   can be remarkably low.

### The community tension

For small towns along the I-35 corridor and in the Permian Basin, the pitch is
jobs and tax revenue. But the reality is more complicated:

- **A 200 MW data center employs 50–150 people** once built. Construction crews
  are larger but temporary.
- **Property-tax abatements** often run 10–20 years, meaning the school district
  and county see limited revenue during the period of highest community impact.
- **Water rights** in West Texas are governed by the rule of capture — first come,
  first served — and data centers are arriving with deep pockets and drilling rigs.

Local water districts in Abilene and Midland have begun demanding **long-term
water-supply agreements** before signing off on projects, a trend likely to spread.

### What to watch

ERCOT's Board of Directors is considering a **queue-management reform** that would
require refundable deposits and milestone deadlines to clear speculative filings.
The April 2026 presentation to the Texas Senate Business & Commerce Committee
signaled that legislators are paying attention.
""",
    },
    # ── Story 4 ──────────────────────────────────────────────────────────────
    {
        "id": "social-license-risk-2026",
        "art": "community",
        "section": "stories",
        "title": "How the Industry Files Your Protest: 'Social License' and the \\$64B Risk Column",
        "seo_title": "'Social license': how the industry files your protest",
        "date": _dt.date(2026, 7, 11),
        "author": "GridWatch AI",
        "tags": ["community", "policy", "site-selection", "risk", "zoning"],
        "summary": (
            "Data-center developers don't have a risk category called 'protests.' "
            "They have 'social license to operate' — and organized community "
            "opposition has now blocked or delayed an estimated \\$64 billion in "
            "projects. Here's how the industry actually scores that risk."
        ),
        "body": """\
Ask a data-center developer whether they worry about protests and you'll get a careful
answer. That's because inside the industry, *"protest"* isn't a risk category. Community
opposition at planning-board hearings gets filed under a quieter, more clinical heading,
and that heading shows how the industry prices local resistance.

### The term of art: "social license to operate"

Borrowed from mining and oil & gas, **social license to operate (SLO)** is the industry's
name for whether a community *tacitly accepts* your project — separate from whether you
have the permits. You can hold every entitlement and still be dead in the water. In 2026,
consultants began urging developers to treat SLO with "the same technical rigor applied
to power and fiber due diligence." Data Center Dynamics coined a companion phrase —
**"social interconnection"** — to sit alongside grid interconnection on the site checklist.

The blunt version, from an engineering-firm white paper this June: *"Data centers don't
fail on power. They fail on public trust."*

### Why the reframing happened: the numbers got real

Community opposition stopped being a soft, hand-wavy concern the moment it started
showing up on balance sheets:

| Metric | Value |
|--------|-------|
| U.S. investment **blocked** by opposition (since mid-2024) | **~\\$18 billion** |
| Investment **delayed** by opposition | **~\\$46 billion** |
| Total affected investment | **~\\$64 billion** |
| Local opposition groups (end of 2024) | ~76 |
| Local opposition groups (April 2026) | 268 |
| Local opposition groups (mid-2026) | **430+ across 40+ states** |
| Restriction/moratorium bills filed | 300+ across 30+ states |

That's a 5x growth in organized opposition groups in eighteen months. When a risk grows
that fast and carries a ten-figure price tag, it stops being a PR footnote and becomes a
column in the underwriting model.

### How the risk actually gets scored

Here's the part residents rarely see. Developers don't guess at community mood anymore —
they buy it as a data product. Site-selection platforms now sell a **"community sentiment
layer"** that scrapes municipal records, meeting transcripts, and hyper-local news, then
runs sentiment analysis to flag friction *before a dollar of capital is committed.*

The scoring is weighted by **topic** and by **geography**:

- **By issue** — negativity ratings that tell developers which objections stick:
  noise pollution **87%**, wildlife impact **83%**, environmental impact **79%**,
  water usage **64%**, direct costs to residents **49%**. Note that *noise* — not
  carbon, not water — tops the list. It's the most visceral and the hardest to spin.
- **By state** — jurisdictions get ranked receptive-to-hostile. Most positive:
  Mississippi (78%), Wyoming (74%), South Carolina (69%). Most negative: West Virginia,
  Delaware, Kansas.

One sobering data point on *whose* voice the coverage reflects: in the media these tools
ingest, **industry sources supply 51% of quotes at 90% positive sentiment**, while
individual citizens are just **4% of quotes at a 6-to-1 negative ratio**. Industry
voices dominate the coverage these models learn from, and residents appear in it
only rarely.

### What "risk" means to developers

Crucially, the industry doesn't fear a picket line directly. It fears what the picket
line *converts into*. Opposition is classified as a **second-order, indirect risk** —
dangerous because it becomes:

- **Entitlement risk** — rezoning denied or, as in Prince William County, Virginia,
  a rezoning **voided in court** on a public-notice technicality that opponents found
  and litigated all the way toward the state Supreme Court.
- **Schedule risk** — permitting delays measured in months and years of carrying cost.
- **Reputational risk** — disclosed in hyperscalers' own 10-Ks as a threat to their
  ability to build capacity.
- **Financing risk** — whether "announced demand" is actually *executable* at the
  proposed site.

That chain, from opposition to delay or denial to stranded capital, is what the
industry is actually pricing. Opposition itself is not the risk; it is the trigger for
risks already in the model.

### The mitigation playbook

How developers respond reveals how they think. The countermeasures — **community-benefit
agreements**, local-hiring pledges, front-loaded water-recycling and renewable
commitments, choosing pro-development counties on purpose, and assembling land through
blandly-named LLCs to avoid attention — are all attempts to build social license
before opposition can organize. The single most effective counter they cite is
unglamorous: **early, continuous communication.** In the industry's reading, opposition
grows when residents are surprised.
""",
    },
    # ── Week in Review ──────────────────────────────────────────────────────
    {
        "id": "week-in-review-2026-08-16",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Amazon Walks Away, UK Rations Water, and Texas Hits the Brakes",
        "seo_title": "Week in review: Amazon walks away, Texas hits the brakes",
        "date": _dt.date(2026, 8, 16),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "water", "Texas", "Maryland",
                 "UK", "noise", "community", "policy"],
        "summary": (
            "This week Amazon abandoned a data center campus in Maryland after "
            "community pushback, UK data centers faced water rationing during a "
            "drought, and Texas launched an audit of 300 data center projects. "
            "Plus: Michigan residents sued over noise, Chicago signed an executive "
            "order, and moratorium proposals multiplied from Indiana to San Antonio."
        ),
        "body": """\
Welcome to the first GridWatch AI Week in Review — a Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. Amazon abandons Calvert County data centers after community pushback

**What happened:** Amazon scrapped plans for a data center campus in
Calvert County, Maryland, citing what it called a changed business
environment. Residents had organized sustained opposition over water use,
noise, and the transformation of agricultural land.

**Why it matters:** This is one of the clearest examples of community
opposition directly influencing a hyperscaler's site-selection decision.
Calvert County isn't a regulatory powerhouse — it's a rural county of about
93,000 people. That opposition relied on organization, turnout at public
hearings, and specific demands. Amazon didn't lose a lawsuit; it withdrew
after that opposition, citing a changed business environment.

*Source: [Capital Gazette, Aug 14](https://www.capitalgazette.com/)*

---

### 2. UK data centers hit with water rationing during drought

**What happened:** Data centers in the United Kingdom were placed under
water-rationing orders as a drought forced regulators to prioritize
residential and agricultural use. The restrictions affected cooling
operations at multiple facilities.

**Why it matters:** This is the first time a major Western economy has
explicitly rationed water *away* from data centers during a drought.
Data centers using evaporative cooling consume roughly
[1.8 liters per kWh](/blog/hidden-water-cost) of electricity — a 100 MW
campus can draw over a million gallons per day. When that competes with
drinking water, regulators face a stark choice.

**What to learn — how data center cooling actually works:**

Most large data centers reject heat one of three ways:

| Method | Water use | Efficiency | Cost |
|--------|-----------|------------|------|
| **Evaporative (wet) cooling** | High — 1.8 L/kWh | Best (PUE 1.1–1.2) | Lowest capex |
| **Air-cooled (dry) cooling** | Near zero | Good (PUE 1.3–1.4) | Higher capex, needs more land |
| **Closed-loop / liquid-to-chip** | Low — recirculates coolant | Excellent (PUE 1.05–1.15) | Highest capex |

Developers default to evaporative cooling because it has the lowest capital
cost, but it also has the highest water draw. The cooling technology chosen
for a campus largely determines how much local water it consumes.

*Source: [The Telegraph, Aug 14](https://www.telegraph.co.uk/)*

---

### 3. Texas launches audit of up to 300 data center projects

**What happened:** Following Governor Abbott's executive order, ERCOT
confirmed it will audit up to 300 large-load projects — most of them data
centers — currently in its interconnection queue. The audit could take
months to complete.

**Why it matters:** Texas's grid operator has
[233 GW of large-load requests](/blog/ercot-queue-explainer) waiting in line.
The audit is the state's first attempt to separate real projects from
speculative queue-squatting. Meanwhile, companies including Meta and Amazon
have signed voluntary commitments to Abbott's proposed standards, signaling
the industry would rather negotiate than face legislation.

**What to learn — the interconnection queue, explained:**

Before a data center can draw power from the grid, it files an
**interconnection request** — essentially raising its hand and saying
"I'd like 200 MW at this location." The grid operator studies whether
the transmission system can handle it, what upgrades are needed, and
who pays.

The problem: filing is cheap, and there's no penalty for filing
speculatively. Developers file early to hold their place, even if the
project is years from breaking ground — or may never be built. This clogs
the queue, delays legitimate projects, and forces grid planners to model
a future that will never arrive.

Abbott's audit is asking a simple question: **which of these 300 projects
are real?**

*Sources: [Houston Public Media, Aug 15](https://www.houstonpublicmedia.org/);
[fox34.com, Aug 15](https://www.fox34.com/)*

---

### 4. Michigan residents sue data center over noise pollution

**What happened:** Residents near a data center in Michigan filed a lawsuit
alleging persistent noise pollution from cooling equipment. The complaint
describes low-frequency hum and fan noise that disrupts sleep and daily life.

**Why it matters:** Noise is one of the most common complaints about
operational data centers, and one of the hardest to fix after construction.
Cooling fans, backup generators, and HVAC systems run 24/7. The sound
isn't always loud in decibel terms — it's the *constancy* and the
low-frequency character that makes it debilitating.

**What to learn — how local noise protections are written:** Noise rules
are usually set before approval, during site plan review. Common elements
include a developer noise study modeling expected dBA levels at the nearest
property line rather than only at the facility boundary; hard limits written
into zoning conditions or a CBA with an enforcement mechanism (many
communities use 55 dBA during the day and 45 dBA at night, measured at the
nearest residence); sound walls and equipment enclosures required as
conditions of approval rather than voluntary commitments; and a
complaint-response protocol specifying who residents contact, how quickly
the operator must respond, and what happens if readings exceed the limit.

*Source: [bgr.com, Aug 12](https://www.bgr.com/)*

---

### 5. Chicago mayor signs executive order for stricter data center regulations

**What happened:** Mayor Brandon Johnson signed an executive order
establishing new standards for data center development in Chicago,
including stricter noise limits, water-use reporting requirements, and
a community-engagement process for proposed facilities.

**Why it matters:** Chicago is one of the largest cities to use executive
authority — rather than waiting for legislation — to set data center
standards. The order creates a framework that other mayors can replicate
without going through a city council vote.

**The limits:** Executive orders are faster than ordinances but weaker,
since the next mayor can revoke them. Making the same standards permanent
would take a city council ordinance.

*Sources: [CBS News, Aug 11](https://www.cbsnews.com/);
[ABC7 Chicago, Aug 11](https://abc7chicago.com/)*

---

### 6. Moratorium wave continues: Indiana, San Antonio, Virginia Beach, and more

**What happened this week:**

- **Indianapolis** — City council advanced a data center pause to the
  planning commission for final approval
  ([WFYI, Aug 11](https://www.wfyi.org/))
- **San Antonio** — Councilmember Galvan called for a moratorium on new
  data center construction
  ([San Antonio Report, Aug 10](https://sanantonioreport.org/))
- **Virginia Beach** — City is considering a 12-month pause on new data
  center applications to develop regulations
  ([WTKR, Aug 15](https://www.wtkr.com/))
- **St. Croix County, WI** — Committee sent a moratorium ordinance to the
  county board
  ([Hudson Star Observer, Aug 15](https://www.hudsonstarobserver.com/))
- **Statesville, NC** — City council advanced a 180-day pause on new
  data centers
  ([WSOC TV, Aug 11](https://www.wsoctv.com/))
- **Aurora, CO** — Council rejected a 6-month moratorium but approved new
  regulations and water-use requirements, a route that skips a moratorium
  entirely
  ([Sentinel Colorado, Aug 11](https://www.sentinelcolorado.com/))

**What to learn — the anatomy of a moratorium:**

A moratorium is a **temporary pause**, not a permanent ban. Its purpose is
to give a community time to write the rules before more projects get
approved under inadequate ones. Here's how they typically work:

- **Duration:** Usually 6–18 months. Longer pauses face legal challenges.
- **Scope:** Can cover all new applications, just large facilities
  (>5 MW), or specific zoning districts.
- **Legal basis:** The community's police power to regulate land use.
  Courts generally uphold temporary pauses if they're tied to a stated
  planning purpose (e.g., "to develop zoning standards for high-intensity
  industrial uses").
- **What happens during the pause:** The planning commission drafts new
  standards — noise limits, setbacks, water-use caps, visual screening,
  community-benefit requirements. The moratorium buys time for this work.
- **What doesn't stop:** Projects with already-issued permits typically
  aren't affected. The pause covers *new* applications.

A moratorium is a first step rather than a final policy; its lasting
effect comes from the rules written during the pause.

> Track active moratoriums on the
> [Moratorium Tracker](/moratoriums.html).

---

### 7. The data center PR blitz is backfiring

**What happened:** Multiple outlets this week noted that the industry's
public-relations campaign — emphasizing jobs and economic development —
is generating more skepticism than support.
[NC Newsline](https://ncnewsline.com/) published an analysis calling the
PR strategy counterproductive; the
[San Antonio Report](https://sanantonioreport.org/) argued residents need
to organize independently of state-level action.

**Why it matters:** The data center industry's standard pitch —
"jobs, tax revenue, innovation" — worked when communities didn't have
information. It's less effective now that residents can look up how many
permanent jobs a data center actually creates (50–150 per facility),
how much water it uses, and what happened to electricity rates in Northern
Virginia. Information asymmetry was the industry's advantage.

*Sources: [NC Newsline, Aug 15](https://ncnewsline.com/);
[San Antonio Report, Aug 15](https://sanantonioreport.org/)*

---

### What to watch next week

- **ERCOT audit timeline** — will the scope narrow under industry pressure?
- **Virginia Beach** — 12-month pause vote expected
- **Congressional hearings** — data center policy continues to surface as
  a midterm issue
- **Water disclosure** — following the UK rationing, pressure for mandatory
  water-use reporting is building in several US states

---

*This is the first of our weekly roundups. Every Sunday we'll cover the
week's most important data center stories and explain the underlying
concepts. Know a story we should cover? Reach
out through the signup form in the site footer.*
""",
    },
    # ── Data center politics go national ───────────────────────────────────
    {
        "id": "data-center-midterms-politics-2026",
        "art": "community",
        "section": "stories",
        "title": "Data Center Opposition Just Became a National Political Force",
        "seo_title": "Data center opposition becomes a national political force",
        "date": _dt.date(2026, 8, 20),
        "author": "GridWatch AI",
        "tags": ["politics", "midterms", "community", "moratorium",
                 "Ohio", "Texas", "Pennsylvania", "Wisconsin", "Wyoming",
                 "Michigan", "New York", "policy", "analysis"],
        "summary": (
            "Axios reports that data center opposition is scrambling the 2026 "
            "midterms. Candidates in both parties are racing to distance themselves"
            " from projects their own leaders spent years courting. What started as"
            " scattered local fights has become a cross-partisan national issue, "
            "and it's changing how campaigns are run."
        ),
        "body": """\
For two years, community opposition to data centers has been dismissed as
NIMBY noise — localized, emotional, and destined to fade once residents
understood the economic benefits. Today, [Axios
reports](https://www.axios.com/2026/08/20/data-center-uproar-2026-midterms)
that this analysis was dead wrong. Data center opposition is now a defining
issue in the 2026 midterms, and it's rewriting the playbook in both parties.

---

### The political map

The scope is striking. This isn't one swing-state story — it's a
coast-to-coast realignment:

- **Ohio:** Former Sen. Sherrod Brown has spent millions branding Republican
  Sen. Jon Husted as "the face of data centers." The NRSC privately warned AI
  companies that a Husted loss could chill industry support nationwide.
- **Texas:** Gov. Greg Abbott — who once declared Texas "the epicenter of AI
  development" — is now pushing to restrict data centers in rural communities
  and strip away tax incentives after Democrat Gina Hinojosa called the state
  the "wild west of data centers."
- **Pennsylvania:** Gov. Josh Shapiro imposed new guardrails this week after
  Republican challenger Stacy Garrity accused him of "rolling out the red
  carpet" for developers.
- **Wisconsin:** GOP nominee Tom Tiffany is running ads attacking his
  Democratic opponent as "data center David Crowley" — putting a Trump ally
  on the same side as a democratic socialist primary rival.
- **Wyoming:** Republican Chuck Gray won his primary after running ads
  promising to "stop data centers" and calling for a federal ban.
- **Michigan:** Democratic Senate nominee Abdul El-Sayed called for state and
  federal moratoriums days before winning his primary.

This is not a partisan issue. It's a populist one. Candidates on the left
and right are reaching the same conclusion: defending data centers costs
votes.

---

### What changed

The political ground under local data center fights has shifted. Four
changes stand out:

**1. The "jobs and investment" talking point has a counter-message now.**

For years, developers and their political allies have led with economic
benefits. That message is now being turned against incumbents. When Brown
calls Husted "the face of data centers," he's making the economic argument
a liability. The subtext is that those jobs came at residents' expense.

**2. Elected officials are changing positions.**

Abbott in Texas. Shapiro in Pennsylvania. Hochul in New York. These aren't
insurgent candidates — they're sitting governors reversing their own
positions because the politics changed. When a governor who courted data
center investment starts restricting it, that's a signal to every planning
board and county commission below them.

**3. The industry knows it has a problem — and its response is revealing.**

Axios quotes a Republican operative saying the hyperscalers' comms teams
"don't know how to fight" and are "just used to fluffy ads and corporate
media." The industry's proposed solution is to expand workforce programs,
community funds, and promises to cover infrastructure costs. Those are
concessions, though none is binding unless it is written into an agreement
with enforcement mechanisms.

**4. The ratepayer-protection pledge sets a new floor.**

President Trump's ratepayer-protection pledge — which Google, Microsoft,
Meta, Oracle, xAI, OpenAI, and Amazon have all signed — requires companies
to cover power generation and grid upgrades. A pledge, however, is not a
permit condition and is not enforceable the way a binding agreement is.

---

### What to watch

The Axios piece describes a gap GridWatch has tracked for months: the
industry treats opposition as a communications problem, while candidates
are treating it as a political force. The [moratorium tracker](/moratoriums.html)
now lists over 100 actions across the country. With the midterms in
November, the open question is how many state legislators, county
commissioners and city council members who have not yet taken a public
position on data centers will do so before the vote.

---

### The bottom line

The industry spent years building bipartisan consensus for the AI buildout.
That consensus is broken. What broke it wasn't an editorial board or a
think tank — it was residents showing up at planning meetings, organizing
on Nextdoor, and telling their elected officials that data centers are a
voting issue.

Candidates in both parties are now treating the costs of data centers, to
water, to electric bills, to quality of life, as an issue voters weigh at
the ballot box.

---

*Source: [Axios, "Data center uproar scrambles the midterm election,"
Aug 20, 2026](https://www.axios.com/2026/08/20/data-center-uproar-2026-midterms)*
""",
    },
    # ── Week in Review: 2026-08-23 ──
    {
        "id": "week-in-review-2026-08-23",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Pennsylvania's Crackdown, New Jersey's Ban Wave, and Nevada Says No to a Dry Basin",
        "seo_title": "Week in review: PA crackdown, NJ ban wave, Nevada says no",
        "date": _dt.date(2026, 8, 23),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Pennsylvania", "New Jersey",
                 "Nevada", "Virginia", "Kansas", "Georgia", "Michigan", "water",
                 "policy", "community"],
        "summary": (
            "This week Pennsylvania's governor signed what Bloomberg Law called "
            "the strictest data center executive order in the country, New Jersey "
            "towns kept banning data centers faster than developers could sue over "
            "it, and Nevada regulators banned new data centers outright in an "
            "over-appropriated water basin. Plus: Kansas cities suing their own "
            "residents over ballot petitions, a DeKalb County win, and Michigan's "
            "moratorium fight goes to court."
        ),
        "body": """\
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. Pennsylvania's governor signs the "strictest" data center order in the US

**What happened:** Governor Josh Shapiro signed Executive Order 2026-05 on
August 18, creating the **GRID** framework — requiring developers to fund
their own power infrastructure, secure local government approval *before*
any state permit, sign enforceable community benefit agreements, and drop
out of the state's Permit Fast Track program entirely. [NBC News](https://www.nbcnews.com/)
described Shapiro taking a hard line against "predatory" developer
practices; [Bloomberg Law](https://news.bloomberglaw.com/) called it the
strictest data center order in the country.

**Why it matters:** Pennsylvania has been one of the most aggressively
courted states for new data center campuses, thanks to cheap natural gas and
a governor who has otherwise embraced the industry. A governor who campaigned
on data centers as an economic win turning around and requiring local
approval before state permitting is a signal of how far the politics have
shifted in a single year — and it flips the leverage: a town's planning
commission now effectively holds a veto that used to belong entirely to the
state.

**What to learn — what an executive order can and can't do:** An executive
order directs state agencies to change how they operate — it can tighten
permit review, require disclosure of previously confidential contract
terms, and condition tax breaks on compliance, the way GRID does. It
generally can't create binding rate caps through legislation, and it can't
bind a future governor, who can rescind it. GRID's designers built around
that weakness with a consent-order model rather than an outright ban —
details worth reading in full in
[Pennsylvania Just Told Data Centers: Build Your Own Power, or Don't Build Here](/blog/pennsylvania-grid-executive-order-2026).
Making the same protections permanent would take legislation codifying
them into statute, which a future governor could not simply rescind. See
our analysis of the broader political shift in
[Data Center Opposition Just Became a National Political Force](/blog/data-center-midterms-politics-2026).

*Sources: [WHYY, Aug 18](https://whyy.org/); [NBC News, Aug 18](https://www.nbcnews.com/);
[Bloomberg Law, Aug 18](https://news.bloomberglaw.com/)*

---

### 2. New Jersey's ban wave keeps growing — and a developer wants \\$300 million for it

**What happened:** Jersey City's council voted unanimously to ban new
standalone data centers in the city's industrial zones, joining a growing
list of New Jersey municipalities — including Bayonne and Howell — that
have passed outright bans rather than temporary moratoriums this year. Days
later, [inc.com](https://www.inc.com/) reported that a developer is seeking
\\$300 million in damages from a New Jersey town over its ban.

**Why it matters:** Most of the country is still debating temporary
*moratoriums* — pauses of 6 to 18 months while a town writes new zoning
rules. New Jersey's wave is different: these are permanent zoning bans, not
pauses. That's a stronger tool, but it also invites a stronger legal
response — developers arguing the ban destroys the value of land they
already control or have under contract.

**What to learn — moratorium vs. outright ban, and why developers sue over both:**

| | Moratorium | Zoning ban |
|--|-----------|-----------|
| **Duration** | Temporary (6–18 months) | Permanent, until repealed |
| **Legal basis** | Police power to pause while writing rules | Police power to zone land use |
| **Developer's likely claim** | "You paused my *pending* application" | "You destroyed the value of land I already hold" |
| **Strongest defense for the town** | Tie it to a stated planning purpose | Show the ban applies to a use category, not one project |

A "regulatory takings" lawsuit — the theory behind the \\$300 million claim —
argues a zoning change went so far it amounts to the government seizing the
property without paying for it. Courts set a high bar for these claims, but
they are most likely when a ban follows a specific project's announcement
rather than a general policy review. Track the state's growing
list on the [moratorium tracker](/moratoriums.html).

*Sources: [Hudson County View, Aug 20](https://hudsoncountyview.com/);
[inc.com, Aug 21](https://www.inc.com/)*

---

### 3. Nevada bans new data centers in an over-appropriated water basin

**What happened:** Nye County commissioners voted to ban new data centers in
the Pahrump Water Basin, which state regulators have already designated as
over-appropriated — meaning more water rights are on paper than the basin
can actually sustain.

**Why it matters:** This is one of the clearest wins so far for a
resource-based argument, rather than a noise or traffic argument. Nevada's
water law follows prior appropriation ("first in time, first in right"),
and an over-appropriated basin means existing water-rights holders —
farms, wells, small water utilities — are already competing for a shrinking
supply. Adding a data center's cooling demand into that basin isn't a
theoretical risk; it's math the state had already done.

**What to learn — basin designations carry legal weight:** State water
authorities (in Nevada, the Division of Water Resources) assign designated
statuses to stressed basins, such as over-appropriated or critical
management area. That designation is the state's own finding, which gives
it more legal weight than general concern about water raised at a hearing.
The proposed cooling technology also matters: evaporative cooling draws far
more water than air-cooled or closed-loop systems, as covered in last
week's issue.

*Sources: [Nevada Current, Aug 20](https://nevadacurrent.com/);
[KSNV, Aug 19](https://news3lv.com/)*

---

### 4. Virginia Beach pauses hyperscale data centers for a year

**What happened:** Virginia Beach's city council approved a 12-month
moratorium on new large-scale data center applications, giving the city time
to write zoning standards. Neighboring Chesapeake moved the same week to
restrict data center development further.

**Why it matters:** Virginia is the most data-center-dense state in the
country, and Hampton Roads has largely been spared the buildout concentrated
in Loudoun and Prince William counties — until now. Two Hampton Roads
cities moving in the same week signals the pattern spreading to a new part
of the state before the facilities are even built, not after residents are
already living with them.

**What to learn — what a moratorium does and doesn't freeze:** A pause
typically applies only to *new* applications filed after the ordinance takes
effect. Projects that already have a complete application on file are often
"grandfathered" and continue under the old rules unless the ordinance
explicitly says otherwise. Whether an ordinance covers applications already
in the pipeline, or only future ones, determines which projects the pause
actually reaches.

*Sources: [WTKR, Aug 19](https://www.wtkr.com/);
[The Virginian-Pilot, Aug 19](https://www.pilotonline.com/);
[WHRO, Aug 19](https://whro.org/)*

---

### 5. Kansas cities are suing their own residents over data center ballot petitions

**What happened:** The city of Edgerton, Kansas, sued residents who filed a
petition seeking a public vote on a proposed data center ban, and a similar
fight played out in El Dorado, where a judge ruled the city must either
adopt a data-center ban itself or put the question to voters.

**Why it matters:** Most states give residents the right to force a
ballot referendum on a local ordinance if they collect enough signatures.
A city suing the *petitioners* — rather than simply certifying or rejecting
the petition — is an aggressive move, and it puts the city in the position
of fighting its own residents' right to vote on the issue rather than
fighting the data center developer.

**What to learn — how petition challenges work:** Most states set specific
rules for what a petition must contain and how many signatures are needed
(often a percentage of votes cast in the last municipal election). A city
challenging a petition's validity is a normal legal step. A lawsuit aimed
at the organizers themselves, asking a court to block the vote entirely, is
a different and more aggressive posture. El Dorado's outcome, a judge
ordering the city to either act or let voters decide, is a precedent for
cases where a city declines to act on a valid petition.

*Sources: [Johnson County Post, Aug 18](https://johnsoncountypost.com/);
[KMBC, Aug 21](https://www.kmbc.com/);
[KSN.com, Aug 22](https://www.ksn.com/)*

---

### 6. A Black DeKalb County community wins its year-long fight against a data center

**What happened:** [Capital B News Atlanta](https://atlanta.capitalbnews.org/)
reported that a Black community in DeKalb County, Georgia, successfully
blocked a massive data center project after nearly a year of organizing.
In the same week, Atlanta's city council utilities committee approved
forming a Data Center Task Force to study the industry's local impact.

**Why it matters:** Data center siting in the Southeast has followed a
pattern documented in multiple environmental-justice studies: developers
disproportionately target land near lower-income and majority-Black
communities, where zoning is often lighter and organized political
opposition is assumed to be weaker. DeKalb's outcome cuts against that
assumption, and it came after a year-long campaign rather than a single
hearing.

**What to learn — task forces are slower, but they can outlast a single
project fight:** A task force doesn't stop any specific proposal the way a
moratorium does. What it can do is build the data and political cover for
stronger permanent rules — recommending noise limits, water reporting, or
a siting map that keeps future projects away from residential areas. Who
sits on a task force, whether residents and community advocates or only
industry and staff representatives, shapes what it recommends. More on how
developers weigh sustained opposition in
[How the Industry Files Your Protest](/blog/social-license-risk-2026).

*Sources: [Capital B News Atlanta, Aug 18](https://atlanta.capitalbnews.org/);
[FOX 5 Atlanta, Aug 17](https://www.fox5atlanta.com/)*

---

### 7. Michigan's moratorium fight moves to the courtroom

**What happened:** A data center developer sued the city of Gibraltar,
Michigan, claiming its one-year moratorium unlawfully halted an
already-in-progress project. In the same week, Republican U.S. Senate
candidate Mike Rogers came out in favor of a statewide, one-year data
center moratorium after new data center investments in the state were
revealed.

**Why it matters:** Gibraltar's lawsuit is the sharpest test yet of whether
a moratorium can be applied to a project that was already under review when
the ordinance passed — the same "was this application already in the
pipeline" question raised in the Virginia Beach story above. Meanwhile,
Rogers backing a moratorium shows data center opposition breaking out of
its usual local-politics lane and into a statewide, partisan campaign
message.

**What to learn — a moratorium is more legally durable when it treats every
pending application the same way.** The strongest legal defense for a town
being sued over a moratorium is consistency: applying the pause to every
project in a category, not carving out exceptions, and documenting the
planning purpose (drafting zoning standards) in the ordinance itself.
Singling out one already-filed project for a "pause" is what invites — and
sometimes wins — a lawsuit like Gibraltar's.

*Sources: [WXYZ Channel 7, Aug 20](https://www.wxyz.com/);
[Michigan Advance, Aug 20](https://michiganadvance.com/)*

---

### What to watch next week

- **Gibraltar, Michigan** — how the court rules on whether the moratorium
  can apply to an already-filed application
- **El Dorado, Kansas** — whether the city adopts a ban itself or the
  question goes to voters
- **Pennsylvania's legislature** — whether lawmakers move to codify
  Shapiro's executive order into statute before it can be reversed by a
  future governor
- **More New Jersey towns** — additional council votes are queued up
  following Jersey City's ban

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out through the signup form in the site
footer.*
""",
    },
    {
        "id": "week-in-review-2026-08-30",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Georgia's Secret OpenAI Contract, New Jersey's New Transparency Law, and a Second California City Bans Data Centers",
        "seo_title": "Week in review: Georgia's OpenAI secret, a second CA ban",
        "date": _dt.date(2026, 8, 30),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Georgia", "New Jersey",
                 "California", "Texas", "PJM", "water", "policy",
                 "transparency", "community"],
        "summary": (
            "This week Georgia regulators approved a confidential 3.2-gigawatt "
            "contract to power OpenAI's \\$20 billion Effingham County data "
            "center and Sen. Warnock answered with a call for a statewide "
            "moratorium, New Jersey's governor signed a law forcing data "
            "centers to report their water and energy use, and Coachella "
            "became the second California city to ban data centers outright. "
            "Plus: a Microsoft-tied New Jersey site accused of running dozens "
            "of unpermitted gas turbines, PJM's plan to make data centers "
            "bring their own power, and ten more communities that paused or "
            "banned data centers in a single week."
        ),
        "body": """\
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. Georgia regulators approve OpenAI's \\$20B power contract — and Warnock answers with a call for a statewide moratorium

**What happened:** Georgia's Public Service Commission approved Georgia
Power's 3.2-gigawatt contract to supply [OpenAI's](https://openai.com/)
roughly \\$20 billion data center in Effingham County on August 27, after
commissioners extended their review timeline once already under public
pressure and added ratepayer-protection provisions before signing off
([thecurrentga.org](https://thecurrentga.org/) called it "PSC boosts
safeguards"). Georgia Power says the contract is part of a larger portfolio
of large-load deals that will save residential customers about \\$950
million a year starting in 2029 — a claim [CleanTechnica](https://cleantechnica.com/)
covered skeptically as "Georgia PSC Approves Secret OpenAI Contract,"
because the underlying contract terms were filed with regulators
confidentially. The next day, Sen. Raphael Warnock visited the future
Effingham County site and called for a statewide data center moratorium,
accusing OpenAI and Georgia Power of striking the deal "in the dark."

**Why it matters:** This is the same pattern GridWatch AI has flagged in
Louisiana, Ohio, and elsewhere: a utility asks its state regulator to
approve a multibillion-dollar contract to serve one customer, the regulator
signs off with the *company's own* savings estimate as the headline number,
and the terms that would let anyone check that estimate stay under seal.
Georgia's PSC did add safeguards this time — but "safeguards were added"
and "the public can verify the number" are two different things, and only
one of them happened here.

**What to learn — what stays public in a confidential docket:** A PSC or
PUC docket is a public record, even when specific contract exhibits are
filed confidentially. Commissioners usually have to explain, in a written
order, why they found a proposed rate or contract "just and reasonable,"
even when the underlying numbers are redacted. When a state's independent
consumer advocate (most states have one) intervenes, its filings are often
less redacted than the utility's. Scale matters too: a statewide
"$950 million" figure divided across millions of ratepayers may come to a
few dollars a month. See how utility bills actually work in
[Why Your Electric Bill Is Going Up — and What Data Centers Have to Do
With It](/blog/utility-bill-explainer-2026). Georgia's own PUC contact
and docket links are on our [PUC directory](/puc.html).

*Sources: [AJC, Aug 27](https://www.ajc.com/); [CleanTechnica, Aug 28](https://cleantechnica.com/);
[thecurrentga.org, Aug 27](https://thecurrentga.org/); [CBS News, Aug 28](https://www.cbsnews.com/)*

---

### 2. New Jersey makes data centers report their water and energy use — and ends a \\$250 million tax break

**What happened:** Gov. Mikie Sherrill signed a package of bills into law,
including one requiring data centers to report their energy and water
usage to the state Board of Public Utilities, and a bipartisan bill from
Assemblyman Macurdy ending roughly \\$250 million in state tax credits for
AI data centers. In the same week, East Brunswick formally banned data
centers across its commercial, business, and industrial zones, and Jackson
Township voted to ban them as well — both joining a growing list of New
Jersey towns that have moved from moratoriums to permanent bans this year.

**Why it matters:** New Jersey is now running two tracks at once: towns are
banning specific projects locally, while the state is building the
disclosure and tax infrastructure to hold *every* data center in the state
accountable, not just the ones a town happens to catch. A reporting mandate
doesn't stop a project the way a ban does — but it creates a public record
of exactly how much water and power a facility uses, which future local
disputes can draw on.

**What to learn — disclosure laws are a different tool than bans, and they
compound over time:** A mandatory reporting law only matters if the reports
are pulled and read once they're filed. Once New Jersey's BPU starts
collecting this data, it is expected to become public record. For
background on how data center water use adds up, see
[the hidden water cost of AI](/blog/hidden-water-cost). For how tax breaks
like the one New Jersey just ended got scrutinized nationally, see
[The \\$327 Million Guess That Became \\$2.5 Billion](/blog/data-center-tax-break-blowouts-2026).

*Sources: [NJ.com, Aug 27](https://www.nj.com/); [NJBIZ, Aug 28](https://njbiz.com/);
[TAPinto, Aug 28](https://www.tapinto.net/); [Bloomberg Law, Aug 27](https://news.bloomberglaw.com/)*

---

### 3. A Microsoft-tied New Jersey data center is accused of running dozens of unpermitted gas turbines

**What happened:** A large AI data center under construction in Vineland,
New Jersey — built by Nebius, with Microsoft as a tenant, and already hit
with a stop-construction order earlier this month over unpermitted fuel
cells — is now accused of operating dozens of natural gas turbines
([Tom's Hardware](https://www.tomshardware.com/) reported 62) and a
1.5-million-gallon liquefied natural gas storage tank without the required
permits. [The Guardian](https://www.theguardian.com/) and
[WHYY](https://whyy.org/) reported that community and environmental groups
are demanding Microsoft halt operations at the roughly \\$19.4 billion
facility, which sits near the Philadelphia metro area, and
[Common Dreams](https://www.commondreams.org/) published an investigation
describing an "army" of unpermitted generators on site.

**Why it matters:** Backup and bridge power at data centers — the gas
turbines and generators that keep a facility running before it has a full
grid interconnection — almost always require their own air permits,
separate from the construction permit for the building itself. When a
developer runs that equipment before the permits are issued, it's usually
because waiting for the permit would have delayed opening the facility, not
because the equipment is exempt from needing one.

**What to learn — where permit status is recorded:** Whether a project is
"fully permitted" is a matter of public record, not company statements.
State environmental agencies' air-permit databases (or, where none exists,
public records requests) show what has actually been issued and for what
equipment. GridWatch AI's own
[project paper-trail tool](/projects.html#records) covers where those
records sit state by state. Projects that touch multiple agencies can also
fall into the gaps between them; see
[One Project, Two Stories: How Data Center Developers Shop the Gaps Between
Agencies](/blog/oversight-gaps-agency-shopping-2026).

*Sources: [The Guardian, Aug 27](https://www.theguardian.com/);
[WHYY, Aug 28](https://whyy.org/); [Tom's Hardware, Aug 29](https://www.tomshardware.com/);
[Common Dreams, Aug 27](https://www.commondreams.org/)*

---

### 4. Coachella becomes the second California city to ban data centers outright

**What happened:** Coachella's city council voted unanimously on August 26
to adopt Ordinance No. 1231, a permanent ban on large-scale data centers in
all zoning districts, replacing a 45-day moratorium the city had adopted in
June alongside terminating its agreement with a developer over a
400-plus-acre, six-data-center campus. Coachella is the second California
city to ban data centers outright, after Monterey Park, and the first in
the Coachella Valley; the mayor has asked staff to explore a ballot measure
to entrench the ban further. The same week, Escondido's city council
approved its own moratorium, and a Fresno councilmember introduced a
proposal for a citywide prohibition.

**Why it matters:** California's fights are increasingly about
*permanence*. A moratorium buys a town time to write rules; an outright
zoning ban, like Coachella's, is meant to be the rule. Exploring a ballot
measure on top of that is a step further still — it's a town trying to
make its own ban harder for a *future* council to undo.

**What to learn — why some towns take a ban to the ballot box:** A city
council that passes an ordinance by a simple majority vote can just as
easily repeal it by a simple majority vote of a differently composed
council two years later. A ballot measure approved directly by voters
typically requires another vote of the people (and sometimes a
supermajority) to undo — making it a stronger, harder-to-reverse form of
the same ban. It's slower and costs more to run, which is why most towns
start with a council ordinance and only take the ballot-measure route once
they're confident the ban has lasting public support. Track every locality
on the [moratorium tracker](/moratoriums.html).

*Sources: [kvcrnews.org, Aug 28](https://www.kvcrnews.org/);
[10News, Aug 24](https://www.10news.com/); [Fresnoland, Aug 29](https://fresnoland.org/)*

---

### 5. Texas's data center "pause" faces its first real scrutiny — and a bot study undercuts one excuse

**What happened:** Gov. Greg Abbott told [Business Insider](https://www.businessinsider.com/)
this week that Chinese bots are not behind the backlash against Texas data
centers, after a researcher found that many of the accounts flagged as
part of a Chinese influence campaign had no followers or engagement at
all. Meanwhile [Texas Public Radio](https://www.tpr.org/) and
[Houston Public Media](https://www.houstonpublicmedia.org/) both published
pieces this week asking, plainly, whether Abbott's audit-and-pause of up to
1,800 data center interconnection requests will actually change anything —
noting it still has no firm completion date and no enforcement mechanism
beyond delaying ERCOT interconnection review. The Washington Post reported
a prominent Texas Republican now predicts the party will lose seats over
the issue.

**Why it matters:** Last week we covered Pennsylvania's executive order
requiring developers to fund their own power infrastructure before getting
a state permit. Texas's "pause" looks similar on the surface but is
weaker: it's a directive to two agencies (ERCOT and the PUCT) to slow
interconnection reviews while they audit, not a new permitting requirement
written into law. Nothing in it stops a future governor — or this one,
after the audit ends — from waving projects through unchanged.

**What to learn — what makes a pause durable:** Three features determine
how much a government "pause" on data center approvals holds: whether it
has a **statutory or regulatory basis** or is purely a directive that could
be reversed at any time, whether it has a **published end date or trigger**
for when it lifts, and what happens to projects **already in the queue**
when it does. Texas's answer to all three is currently "unclear," which is
different from Nevada's
water-basin ban or Coachella's ordinance above, both of which rest on a
specific legal finding. For background on what's actually backed up in the
queue Abbott paused, see
[233 GW of Demand Is Waiting in Line: Inside ERCOT's Data Center Queue](/blog/ercot-queue-explainer)
and [Texas Just Froze 474 GW of Data Center Interconnections. Here's What
It Means.](/blog/texas-ercot-queue-freeze-2026)

*Sources: [Business Insider, Aug 29](https://www.businessinsider.com/);
[Texas Public Radio, Aug 28](https://www.tpr.org/);
[Houston Public Media, Aug 27](https://www.houstonpublicmedia.org/);
[The Washington Post, Aug 29](https://www.washingtonpost.com/)*

---

### 6. PJM wants new data centers to bring their own power — or get curtailed first

**What happened:** Grid operator PJM, which serves 13 states plus D.C.,
proposed new rules that would require large new data centers to either
bring their own dedicated generation or agree to be curtailed first when
the shared grid is under stress, rather than drawing on the grid at full
capacity by default the way existing customers do. The proposal follows a
report from PJM's own independent market monitor that data center load
made up roughly 9% of PJM's wholesale electricity costs so far in 2026.

**Why it matters:** This is the same idea behind Pennsylvania's executive
order and Georgia Power's large-load tariffs — new data center demand
shouldn't get to draw on infrastructure that existing residential
ratepayers already paid to build — but PJM is proposing to apply it at the
grid-operator level, across its entire multi-state footprint, rather than
state by state.

**What to learn — what "bring your own power" actually means:** Instead of
getting the same priority grid access as an existing factory or
neighborhood, a large new load under this kind of rule either (a) builds
or contracts for generation that matches its own draw, so it isn't relying
on the shared grid at peak, or (b) accepts that it will be the first thing
curtailed — cut off, temporarily — when supply gets tight, before any
residential circuit is touched. It doesn't ban data centers or cap their
growth; it changes who bears the risk when the grid is stressed. For more
on how data center load has already pushed up PJM capacity prices, see
[Five Auctions, \\$29 Billion: How Data Centers Took Over the PJM Capacity
Market](/blog/pjm-capacity-auction-ratepayer-shock-2026).

*Sources: [Utility Dive, Aug 27](https://www.utilitydive.com/);
[Virginia Mercury, Aug 27](https://virginiamercury.com/);
[WWBT/NBC12, Aug 27](https://www.nbc12.com/)*

---

### 7. Ten more communities paused or banned data centers this week

Beyond the stories above, at least ten more local governments moved on
data centers in the past seven days:

| Locality | State | Action | Duration / scope |
|--|--|--|--|
| Carlton County | MN | Moratorium, unanimous | 1 year |
| Elkhart | IN | Moratorium (data centers + battery storage), unanimous | Until new ordinance |
| Cary | NC | Moratorium, unanimous | 18 months |
| Savannah | GA | Moratorium | 155 days |
| Palm Beach County | FL | Moratorium, initial approval | 1 year |
| Nehawka | NE | Ban (village-level) | Standing |
| Harford County | MD | Ban — first county in Maryland to ban data centers | Standing |
| Pierce County | WA | Ban, unincorporated areas only | 1 year |
| Isanti | MN | Moratorium extended | 1 year |
| Lancaster County | NE | Moratorium introduced | Not yet voted |

**What to learn — county bans and city limits:** Pierce County's ban, like
several others this year, applies only to *unincorporated* areas, meaning
land outside any city or town's own boundary. Land inside an incorporated
city within that county may not be covered by the county ordinance at all;
covering it would take a separate ordinance from the city council. The
ordinance itself specifies which map it applies to.

*Sources: [fox21online.com, Aug 25](https://www.fox21online.com/) (Carlton County);
[WSBT, Aug 28](https://www.wsbt.com/) (Elkhart); [WRAL, Aug 28](https://www.wral.com/) (Cary);
[WTOC, Aug 28](https://www.wtoc.com/) (Savannah); [WPTV, Aug 28](https://www.wptv.com/) (Palm Beach County);
[KETV, Aug 28](https://www.ketv.com/) (Nehawka); [Inside Towers, Aug 28](https://www.insidetowers.com/) (Harford County);
[The News Tribune, Aug 27](https://www.thenewstribune.com/) (Pierce County);
[isanti-chisagocountystar.com, Aug 27](https://www.isanti-chisagocountystar.com/) (Isanti);
[Nebraska Public Media, Aug 27](https://nebraskapublicmedia.org/) (Lancaster County)*

---

### What to watch next week

- **Palm Beach County, FL** — whether commissioners give final approval to
  the one-year moratorium after this week's initial vote
- **Fresno, CA** — whether the full council takes up the citywide ban
  proposal
- **Coachella, CA** — whether the mayor's proposed ballot measure to
  entrench the data center ban moves forward
- **Texas** — whether Abbott's audit gets a firm completion date, or
  legislators call the special session Democrats have requested
- **Vineland, NJ** — how state and local regulators respond to the
  unpermitted-turbine allegations at the Nebius/Microsoft site

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-09-13",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Kentucky Bans Data Centers for Good, a Virginia Farmer Loses His Land, and the EPA Moves to Cut the Public Out of Air Permits",
        "seo_title": "Week in review: KY's permanent ban, EPA cuts comment",
        "date": _dt.date(2026, 9, 13),
        "author": "GridWatch AI",
        "tags": [
            "week in review",
            "moratorium",
            "Kentucky",
            "Georgia",
            "Virginia",
            "New Jersey",
            "water",
            "air permits",
            "tax incentives",
            "community",
        ],
        "summary": (
            "This week Woodford County, Kentucky became the state's first county to "
            "permanently ban data center construction, Chatham County, Georgia enacted "
            "a 155-day pause to study one, and a Virginia judge upheld a county's "
            "eminent-domain taking of a farmer's land for a water project residents fear "
            "is really for a data center. Plus: the EPA's push to drop the federal "
            "requirement that states take public comment before approving many air "
            "permits, a Microsoft-tied New Jersey site caught running 45 generators with "
            "no permit at all, and more than ten states start ripping up the tax breaks "
            "they handed data centers."
        ),
        "body": """\
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. Woodford County, Kentucky becomes the first county in the state to permanently ban data centers

**What happened:** The Woodford County Fiscal Court voted unanimously on
Tuesday, September 8 to ban data centers, along with landfills and
large-scale battery storage systems, countywide, according to the
[Kentucky Lantern](https://kentuckylantern.com/) and
[WKYT](https://www.wkyt.com/). The fiscal court worked with the city
councils of Versailles and Midway — the county's two incorporated cities —
to pass matching ordinances, so the ban is not limited to unincorporated
land the way many county-level actions are. Judge-Executive James Kay told
the Lantern: "The future of Woodford County's economy is not industry and
data centers. The future is farming." [WKYT](https://www.wkyt.com/) had
reported the fiscal court's first move toward the ban back in June; Tuesday's
vote made it final.

**Why it matters:** This is a permanent zoning prohibition, not a pause —
Kentucky's first. Most of the moratorium rows on our own tracker are
time-limited by design, bought to write rules before an application arrives.
Woodford County skipped that step and went straight to "not allowed here,"
citing farmland preservation rather than any specific pending project.

**What to learn — a county ban only holds if its cities pass one too:**
A board of county commissioners or a fiscal court almost never has zoning
authority inside an incorporated city sitting inside the county — that city
has its own council and its own zoning map. A countywide-sounding ban may
cover only unincorporated land, in which case a developer can target land
inside city limits instead. Woodford County closed that door by
getting Versailles and Midway to act at the same time. See Kentucky's row on
our [moratorium tracker](/moratoriums.html) and the
[Kentucky state page](/states/kentucky.html).

*Sources: [Kentucky Lantern, Sep 10](https://kentuckylantern.com/);
[WKYT, Sep 9](https://www.wkyt.com/); [WEKU, Sep 11](https://www.weku.org/)*

---

### 2. Chatham County, Georgia pauses data centers 10 megawatts and up for 155 days — closing a loophole for repurposed warehouses

**What happened:** The Chatham County Board of Commissioners voted Friday,
September 11 to impose a 155-day moratorium on new data center development
of 10 megawatts or larger in unincorporated parts of the county, and on
converting existing warehouses or industrial buildings to data-center use,
according to [The Current](https://thecurrentga.org/) and
[WSAV-TV](https://www.wsav.com/). Commissioner Dean Kicklighter had proposed
a full year; the county attorney recommended the shorter window instead. The
pause is meant to give staff time to study the impact on public resources
before any application is decided, and commissioners floated extending
restrictions to smaller "micro" data centers later.

**Why it matters:** Chatham is now the third Coastal Georgia government to
act, after Savannah's own 155-day moratorium in late August (which we
covered [two weeks ago](/blog/week-in-review-2026-08-30)) and pauses in
Garden City and Bloomingdale — but those are separate city governments
inside the same county, each with its own zoning map. Chatham's new
ordinance only reaches the unincorporated county; land already inside
Savannah, Garden City or Bloomingdale answers to that city's own rules, not
this one.

**What to learn — a size threshold and a conversion clause are both doing
real work:** Writing the pause to cover "10 MW and up" keeps it from
sweeping in a small server closet, but it also means anything proposed at
9.9 MW falls outside it entirely — worth watching whether an applicant
resizes a project to duck the line. The conversion clause matters just as
much: without it, a developer could buy an existing warehouse already zoned
for industrial use and skip site-plan review altogether. A moratorium
that names no size threshold and says nothing about converted buildings
may cover less than it appears to.
See our [Georgia state page](/states/georgia.html) for the rest of this
year's coastal moratorium wave.

*Sources: [The Current, Sep 11](https://thecurrentga.org/);
[WSAV-TV, Sep 12](https://www.wsav.com/);
[WTOC, Aug 28](https://www.wtoc.com/)*

---

### 3. A Virginia judge upholds a county's eminent-domain taking of a farmer's land for a water project residents call a data-center pipeline in disguise

**What happened:** Caroline Circuit Court Judge Dennis Hupp ruled against
farmer Cory Garrett's bid to invalidate Caroline County's 2024 taking of 11
acres of his Tidewater Trail land for a planned water-intake and treatment
facility on the Rappahannock River, according to the
[Fredericksburg Free Press](https://www.fredericksburgfreepress.com/),
which first reported the ruling September 3; the case drew renewed national
coverage this week from [The Cool Down](https://www.thecooldown.com/) and
[The Nerd Stash](https://thenerdstash.com/). Garrett's attorney argued the
2024 taking was premature because the county had not yet secured its state
withdrawal permits; Hupp disagreed, writing that "the construction and
operation of a water intake and treatment facility supplying water to the
general public is a public use." The county's original 2024 offer for the
land was $78,400.

**Why it matters:** The county's permit history is the part residents keep
pointing to. Caroline's 2024 state withdrawal application originally sought
13.9 million gallons a day and included language about "industrial
cooling" — language the county removed before lowering the request to 9
million gallons a day later that year, even though local zoning already
bars data centers from using potable water for cooling. Virginia's DEQ
approved the withdrawal permit in late 2025, and the Virginia Marine
Resources Commission voted 8–0 in June 2026 to approve construction on the
land already taken from Garrett. The Rappahannock Tribe is separately
appealing DEQ's permit approval in a case a judge has allowed to proceed.

**What to learn — what got removed from a permit application matters
too:** A county can drop a phrase like "industrial cooling" from a filing
without changing the pipeline's route, capacity, or ultimate customers.
Earlier versions of a filing remain public record after the wording
changes, though they do not answer who the customers of the new capacity
will be. Once land has been taken under eminent domain for a declared
"public use," courts have set a high bar for reversing it later, so
challenges after the fact face long odds. See our breakdown of how these
numbers work in
[The Hidden Water Cost of Your AI Prompt](/blog/hidden-water-cost) and
Virginia's entries on the [moratorium tracker](/moratoriums.html).

*Sources: [Fredericksburg Free Press, Sep 3](https://www.fredericksburgfreepress.com/);
[The Cool Down, Sep 11](https://www.thecooldown.com/);
[The Nerd Stash, Sep 12](https://thenerdstash.com/)*

---

### 4. The EPA moves to drop the federal floor requiring public notice before many data-center generator permits

**What happened:** [Capital B News](https://capitalbnews.org/) reported this
week on an EPA proposal, published July 7 and now past its public comment
period, that would eliminate the federal requirement in 40 CFR 51.161 that
states give the public notice and at least 30 days to comment before
approving many "minor source" air permits — the category that covers the
diesel generators and gas turbines used as backup and behind-the-meter power
at data centers, along with landfills, asphalt plants and factories,
according to [Federal News Network](https://federalnewsnetwork.com/), which
first reported it in early September. The comment period on the proposal
closed August 21; nearly 200 advocacy groups and more than a dozen states
have formally objected. EPA is expected to finalize the rule next year.

**Why it matters:** Data centers are usually permitted as "minor" sources
under the Clean Air Act because their individual generators fall below
major-source emissions thresholds, even when a site runs dozens of them at
once. That makes this specific federal requirement — not the more familiar
major-source review most people picture — the actual public comment window
most data-center generator permits go through today. Cutting the federal
floor wouldn't ban states from keeping their own notice-and-comment rules,
but it would let states that don't have an independent statutory requirement
drop the practice entirely.

**What to learn — whether state comment rights survive on their own:**
Some states have their own
public-participation statutes for air permits that exist independently of
the federal minimum EPA is proposing to remove; others rely entirely on the
federal requirement and would lose the practice the day it disappears.
Which group a state falls into depends on whether its own law requires
public notice and comment for minor-source permits regardless of what EPA
does. The story right below is exactly what this comment window is supposed
to catch.

*Sources: [Capital B News, Sep 10](https://capitalbnews.org/);
[Federal News Network, Sep 4](https://federalnewsnetwork.com/);
[Salt Lake Tribune, Aug 26](https://www.sltrib.com/)*

---

### 5. A Microsoft-tied New Jersey data center was running 45 generators with no air permit at all — the thing we flagged two weeks ago

**What happened:** A [Floodlight](https://floodlightnews.org/) investigation
published August 27 used thermal drone footage to show the DataOne USA data
center under construction in Vineland, New Jersey running at least 45 of
its 62 on-site generators, even though the New Jersey Department of
Environmental Protection says it has issued no air permits — and has none
under review — for generators at the site. NJDEP observed the generators
during a July 29 site inspection and had not made a compliance
determination as of this week's renewed coverage from
[Community News](https://communitynews.org/) and
[Latitude Media](https://www.latitudemedia.com/). The site is being built
for DataOne to supply Nebius, which holds a roughly \\$17 billion, five-year
contract to provide Microsoft with GPU capacity there — the same project
on our own [Vineland community page](/communities/vineland-nj.html) — and
sits about a mile from two schools. Former EPA air enforcement chief Bruce
Buckheit told Floodlight that federal and state law require a final permit
before generators are even brought onsite, let alone switched on, and that
"one might be seeing administrative enforcement action" soon.

**Why it matters:** We flagged this exact site as one to watch in our
[August 30 roundup](/blog/week-in-review-2026-08-30), when the allegations
first surfaced. This week's reporting confirms the specifics: not an
incomplete permit or a paperwork lag, but generators already running with no
application even filed. It's a live example of what the EPA's proposed
comment-period rollback in the story above is actually deciding the fate of.

**What to learn — equipment can arrive and start running before the permit
paperwork does:** Whether an air permit has been issued or applied for at a
specific address is public record whether or not a comment period is open,
and a state air permitting office can confirm it for a site where
generators or turbines are already visible.

*Sources: [Floodlight, Aug 27](https://floodlightnews.org/);
[Latitude Media, Aug 31](https://www.latitudemedia.com/);
[Community News, Sep 12](https://communitynews.org/)*

---

### 6. More than ten states start ripping up the tax breaks they gave data centers

**What happened:** The [Wall Street Journal](https://www.wsj.com/) reported
this week that more than ten states have paused, frozen or moved to cancel
data-center tax exemptions they previously granted, as summarized by
[Daily Signal](https://www.dailysignal.com/) and [Quartz](https://qz.com/).
Texas Gov. Greg Abbott and
Pennsylvania Gov. Josh Shapiro have each taken steps to pause or restrict new
development; legislators or governors in Illinois, New Jersey, Washington
and others have moved to curb their own incentives; and Ohio Gov. Mike
DeWine froze new applications outright, with some state legislators pushing
to repeal the tax break entirely and reopen existing agreements with Amazon,
Meta and Google. Ohio's exemption cost the state more than \\$1.5 billion in
2025 — over ten times its original estimate, per the Journal's reporting.

**Why it matters:** These exemptions were sold to legislatures as a
low-cost way to attract investment; Ohio's actual cost coming in ten times
over the original estimate is the number driving most of this reversal
nationally, not water or noise complaints alone. Reopening a benefit already
granted to a built facility is a much harder legal fight than freezing new
applications — most of the actions reported this week are the latter, not
the former.

**What to learn — clawback terms decide what can be undone:** A tax exemption granted by
statute or by a negotiated development agreement usually specifies, in
writing, whether the state can revoke or recapture it and under what
conditions — job-count minimums, investment thresholds, a sunset date.
Those terms determine whether a deal already signed can be undone by
statute, which is the harder fight some Ohio legislators are now
attempting, distinct from the new-application freezes most other
states have managed so far.

*Sources: [Wall Street Journal, Sep 9](https://www.wsj.com/);
[Daily Signal, Sep 9](https://www.dailysignal.com/);
[Quartz, Sep 9](https://qz.com/)*

---

### What to watch next week

- **Vineland, NJ** — whether NJDEP issues a compliance determination or
  enforcement action against DataOne over the unpermitted generators
- **EPA's minor-source permit rule** — any signal on when the agency moves
  toward finalizing it, given opposition from nearly 200 groups and a dozen-
  plus states
- **Caroline County, VA** — whether Cory Garrett appeals Judge Hupp's ruling,
  and the status of the Rappahannock Tribe's separate appeal of the DEQ
  withdrawal permit
- **Chatham County, GA** — what the 155-day study finds, and whether
  commissioners extend restrictions to smaller "micro" data centers
- **Ohio** — whether legislators succeed in reopening tax agreements already
  signed with Amazon, Meta and Google, not just freezing new applications

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-09-20",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Virginia's Governor Cracks Down on Data Centers Statewide, a New Jersey Site Spills Diesel Into the Meadowlands, and a Judge Exempts One Developer From a North Carolina Ban",
        "seo_title": "Week in review: VA's new rules, NJ diesel spill, TX probe",
        "date": _dt.date(2026, 9, 20),
        "author": "GridWatch AI",
        "tags": [
            "week in review",
            "moratorium",
            "Virginia",
            "Ohio",
            "North Carolina",
            "New Jersey",
            "Texas",
            "New Mexico",
            "water",
            "community",
        ],
        "summary": (
            "This week Ohio crossed 125 active local data-center moratoriums with 18 more "
            "communities voting in November, a North Carolina judge let one developer's "
            "project proceed despite the county's standing ban because it had vested "
            "rights before the ban took effect, and Virginia's governor rolled out the "
            "most sweeping statewide data-center rules in the country. Plus: a New Jersey "
            "data center spilled thousands of gallons of diesel into a Hackensack River "
            "tributary, New Mexico's Democratic governor nominee pledged a moratorium "
            "while taking data-center donors' money, and Texas's attorney general opens "
            "an investigation into a data center proposed on land deeded for a park."
        ),
        "body": """\
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. Ohio crosses 125 active local moratoriums, and voters in four cities decide bans of their own in November

**What happened:** [Ohio Capital Journal](https://ohiocapitaljournal.com/)
reported this week that at least 138 Ohio municipalities and townships now
have active data-center moratoriums, with the outlet's running count putting
the number of currently active moratoriums above 125 — 23 of them outright
bans and roughly 23 more under consideration. Separately, the outlet
reported that 18 Ohio communities will have data-center measures on their
November ballots, including Urbana, which will vote on a charter amendment
banning any data center drawing more than 7.5 megawatts, and Hubbard, the
only Ohio city voting on a full permanent ban this fall. A Bowling Green
State University poll the outlet cited found 78% of Ohioans support a
moratorium until more is known about the industry's effects, and 75% oppose
construction in their own community specifically.

**Why it matters:** This is what a statewide pattern actually looks like
counted up, not estimated — a state where the industry has had a genuinely
difficult year is also a state where dozens of separate local governments
reached the same conclusion independently, several of them now putting the
question directly to voters rather than leaving it to a council vote alone.

**What to learn — a ballot measure and a council moratorium are different
tools with different durability:** A council-passed moratorium can be
reversed by the next council election or renegotiated with a developer's
lawyers; a charter amendment approved directly by voters is generally much
harder for a future council to undo on its own. Which path is available
depends on what a state's election law allows at the local level, and on
whether a council refers the question to the ballot instead of deciding it
itself. Ohio
communities are on our [moratorium tracker](/moratoriums.html); see the
[Ohio state page](/states/ohio.html) for the full list.

*Sources: [Ohio Capital Journal, Sep 18](https://ohiocapitaljournal.com/);
[Ohio Capital Journal, Sep 14](https://ohiocapitaljournal.com/)*

---

### 2. A North Carolina judge lets a data center proceed despite Chatham County's moratorium — not because the ban is invalid, but because this one developer got there first

**What happened:** Superior Court Judge John Morris granted summary
judgment to Eco TIP West, exempting its roughly 75-megawatt, $11 million
data center project from Chatham County's year-old moratorium, according to
[Carolina Journal](https://www.carolinajournal.com/) and
[Law360](https://www.law360.com/). The judge found that county planning
staff had met with the developer as far back as October 2025 — months
before commissioners enacted the moratorium in February 2026 — and treated
that pre-moratorium engagement as equivalent to a vested right to proceed.
The county was also ordered to pay the developer's attorney's fees, with a
later hearing to set damages.

**Why it matters:** Chatham County's moratorium itself was not struck down
— it remains in force, and our own tracker still lists it as
[Enacted](/moratoriums.html). What changed is narrower and, for other
communities, more instructive: a court found this specific applicant had
already acquired a vested right to build before the ban existed, based on
informal staff contact rather than a signed permit.

**What to learn — "vested rights" can attach earlier than a permit, and a
moratorium can't retroactively erase it:** Most states' vested-rights
doctrine protects a developer who has taken substantial, good-faith steps
toward a project — which can include site-plan meetings with staff, not
only an issued permit — before a new ordinance takes effect. For a
moratorium drafted in response to a known project, how far back the
county's own staff contact with that developer goes can decide whether a
vested-rights claim like this one succeeds. A pause written before any known
applicant exists, like the ones we've
[covered before](/blog/week-in-review-2026-09-13), is much harder to
undermine this way. See [Chatham County's community page](/communities/chatham-county-nc.html).

*Sources: [Carolina Journal, Sep 18](https://www.carolinajournal.com/);
[Law360, Sep 18](https://www.law360.com/);
[Raleigh News & Observer, Sep 18](https://www.newsobserver.com/)*

---

### 3. Virginia's governor rolls out the most sweeping statewide data-center rules in the country — two days after the state's largest-ever fine against one

**What happened:** Gov. Abigail Spanberger unveiled a
[Data Center Accountability Framework](https://www.governor.virginia.gov/)
and signed Executive Order 22 to put its first pieces into effect
immediately, according to [Virginia Mercury](https://virginiamercury.com/),
[The Hill](https://thehill.com/) and [Politico](https://www.politico.com/).
The order eliminates by-right approval for any data center drawing more
than 25 megawatts, requiring local government sign-off instead; bans
executive-branch agencies from signing non-disclosure agreements over data
center projects; directs the state to write noise regulations for the
industry; and creates a new AI Task Force. It follows, by two days, Virginia
DEQ's announcement that Microsoft would pay roughly \\$2.5 million — the
largest civil penalty the agency has ever assessed a data center — after
its Leesburg facility ran 62 emergency backup generators for a full week
during a June 2025 substation outage and exceeded its permitted nitrogen
oxide, particulate and volatile-organic-compound limits, per
[Virginia Business](https://virginiabusiness.com/) and
[CBS News](https://www.cbsnews.com/).

**Why it matters:** Virginia is the country's largest data-center market,
and by-right approval — meaning a project meeting existing zoning could be
built without a fresh public hearing — has been the single biggest
procedural complaint from residents there for years. Ending it for anything
over 25 MW is a structural change to who gets a hearing, not just a new
disclosure form. The Microsoft fine, arriving just before it, is also the
clearest evidence yet that the backup generators this framework is aimed at
are the same ones [we wrote about](/blog/week-in-review-2026-09-13) two
weeks ago in the context of the EPA's proposal to loosen federal air-permit
comment rules — Virginia's fine shows a state enforcing its own permit
limits without any federal comment rule doing the work.

**What to learn — what "by-right" means:** A
by-right use is one a zoning code already allows outright, with no public
hearing required before a permit issues; a special-use or conditional-use
permit requires one. A data center proposed as by-right typically moves
forward with no hearing notice to neighbors at all. Whether a parcel's
current zoning classifies data centers as by-right, and whether a
statewide change like Virginia's reaches that zoning district, decide who
gets a hearing. See our
[Virginia state page](/states/virginia.html) for the framework's full text
and the reaction from both sides.

*Sources: [Virginia Mercury, Sep 18](https://virginiamercury.com/);
[The Hill, Sep 18](https://thehill.com/); [Politico, Sep 18](https://www.politico.com/);
[Virginia Business, Sep 16](https://virginiabusiness.com/);
[CBS News, Sep 16](https://www.cbsnews.com/)*

---

### 4. New Mexico's Democratic governor nominee pledges a data-center moratorium — while data-center executives are funding her campaign

**What happened:** Deb Haaland, the Democratic nominee for New Mexico
governor, announced an eight-point plan that includes signing an executive
order on her first day in office to pause new large-scale data-center
projects until statewide protections are in place, according to
[Source New Mexico](https://sourcenm.com/) and
[The Hill](https://thehill.com/). [Searchlight New
Mexico](https://searchlightnm.org/) reported the same week that Haaland's
campaign has received roughly \\$87,000 from donors tied to data-center
developers — including about \\$75,000 traced to individuals matching
leadership at Oracle and Clayco, and \\$12,400 from an Oracle subsidiary
directly — with several of those donors connected to the contested Project
Jupiter data center in Doña Ana County.

**Why it matters:** A moratorium pledge from a candidate whose campaign has
taken money from the industry it would pause is not proof the pledge is
hollow, but it is the kind of fact campaign-finance disclosures exist to
make public. Haaland's plan would set a statewide floor while
letting counties adopt stricter rules or outright bans, meaning it does not
preempt tougher local action already underway.

**What to learn — donor lists are public before the vote:** Every state
publishes candidate contribution data, usually searchable by employer or
donor name, well before election day. Contributions from a developer, its
executives, or shell entities tied to a specific project are often on file
weeks before a reporter writes about them. Officials' records are tracked
on our [officials scorecard](/scorecard.html).

*Sources: [Searchlight New Mexico, Sep 18](https://searchlightnm.org/);
[Source New Mexico, Sep 17](https://sourcenm.com/);
[The Hill, Sep 17](https://thehill.com/)*

---

### 5. A New Jersey data center spills thousands of gallons of diesel into a Hackensack River tributary — and the company blames a "computer glitch"

**What happened:** More than 5,000 gallons of diesel fuel discharged from a
storage tank outside Equinix's NY2 data center in Secaucus on the evening
of September 11, with some of it reaching Anderson Creek, a tributary of
the Hackensack River, according to the
[Bergen Record](https://www.northjersey.com/) and
[NJ.com](https://www.nj.com/). New Jersey's Department of Environmental
Protection said the spill resulted from two broken valves in the tank's
routine filtration process; Secaucus Mayor Michael Gonnelli told reporters
he had been informed the cause was a "computer glitch." Contractors were
still removing oil from the creek as of this week's coverage, and the state
says the spill has been contained.

**Why it matters:** Diesel is stored on nearly every large data center site
specifically to fuel the backup generators this whole newsletter keeps
coming back to — the same equipment behind Virginia's record Microsoft fine
above. A spill from the fuel tank itself, rather than from generator
exhaust, is a reminder that the infrastructure risk isn't only air
emissions; a bulk fuel tank near a waterway is a spill risk under normal
operation, glitch or not.

**What to learn — what's stored on site, not only what's burned:** A
site's air permit covers what a generator emits when it runs, but a
separate set of state rules — usually administered by the same environmental
agency, often called something like a "discharge prevention" or spill
program — governs how much fuel can be stored on site and what containment
is required around the tank. A facility with generators installed
therefore has two separate compliance records: its air permit status, and
its spill prevention and containment plan for fuel storage. See our breakdown of
water and resource risk in
[The Hidden Water Cost of Your AI Prompt](/blog/hidden-water-cost).

*Sources: [Bergen Record, Sep 14](https://www.northjersey.com/);
[NJ.com, Sep 15](https://www.nj.com/);
[The New York Times, Sep 17](https://www.nytimes.com/)*

---

### 6. Texas's attorney general opens an investigation into a data center proposed on land deeded for a park

**What happened:** Texas Attorney General Ken Paxton announced his office
is investigating whether a 1999 deed restriction limiting a Taylor, Texas
parcel to future use "as parkland" was properly modified or released before
the land was sold for a data center, according to
[KUT](https://www.kut.org/) and
[USA Today](https://www.usatoday.com/). The land passed from a family, to a
nonprofit holding it in trust for parkland, to the city of Taylor in 2004,
to the Taylor Economic Development Corporation in 2009, which sold it in
April 2025 for \\$10 million to the company behind the proposed Blueprint
Data Centers project. Paxton said he may seek court intervention if the
deed restriction was disregarded rather than lawfully released.

**Why it matters:** Land that passes through several public and
quasi-public owners over two decades can lose track of the restrictions
attached to it — deliberately or not — well before a private buyer ever
shows up. Whether this specific restriction was properly released is now a
legal question for a court, not a settled fact either side can claim yet.

**What to learn — how deed restrictions follow land:** County deed and property records are public and
usually searchable online by parcel number; a restriction like "for use as
parkland" typically has to be formally released, amended, or litigated away
— it doesn't lapse just because the land changed hands. Land that was once
public, donated, or held by an economic development authority is where such
restrictions can turn up, and the full deed chain is public record. See
[Texas's state page](/states/texas.html) for the rest of this year's
water-reporting and siting fights there.

*Sources: [KUT, Sep 17](https://www.kut.org/);
[USA Today, Sep 19](https://www.usatoday.com/);
[The Business Journals, Sep 18](https://www.bizjournals.com/)*

---

### 7. Eight more communities paused or banned data centers this week

Beyond the stories above, at least eight more local governments moved on
data centers in the past seven days:

| Locality | State | Action | Duration / scope |
|--|--|--|--|
| Calexico | CA | Permanent ban | Standing |
| Newark | NJ | Moratorium | 12 months |
| Statesville | NC | Moratorium, unanimous | 180 days |
| Sauk County | WI | Moratorium | 18 months |
| Richmond | CA | Moratorium — third Bay Area city to enact one | 45 days |
| Greenfield | MA | Moratorium | 1 year |
| Cumberland | RI | Ban in zoning ordinance, 6-1 vote | Standing |
| Loveland | CO | Large-scale application freeze | 1 year |

**What to learn — "third Bay Area city" is worth noticing on its own:**
When the same action spreads to a third, then a fourth city in one metro
area within weeks, later councils are usually not deciding the underlying
question from scratch — they're often adopting language modeled closely on
the city that acted first.

*Sources: [Calexico Chronicle, Sep 18](https://www.calexicochronicle.com/)
(Calexico); [TAPinto, Sep 17](https://www.tapinto.net/) (Newark);
[WBTV, Sep 15](https://www.wbtv.com/) (Statesville);
[WMTV, Sep 16](https://www.nbc15.com/) (Sauk County);
[NBC Bay Area, Sep 16](https://www.nbcbayarea.com/) (Richmond);
[Greenfield Recorder, Sep 17](https://www.recorder.com/) (Greenfield);
[Uprise RI, Sep 18](https://upriseri.com/) (Cumberland);
[Reporter-Herald, Sep 16](https://www.reporterherald.com/) (Loveland)*

---

### What to watch next week

- **Chatham County, NC** — whether the county appeals Judge Morris's ruling,
  and what damages the follow-up hearing sets
- **Virginia** — whether the General Assembly takes up the legislative
  pieces of Spanberger's framework that an executive order alone can't
  reach, including the by-right change for existing pending applications
- **New Mexico** — whether Haaland's campaign returns or keeps the
  data-center-linked donations, and how her Republican opponent responds
- **Secaucus, NJ** — the final DEP assessment of how much diesel actually
  reached Anderson Creek, and whether Equinix faces a separate penalty
  beyond cleanup costs
- **Taylor, TX** — whether Paxton's office seeks a court order before
  construction on the site advances further
- **Ohio** — turnout and results in the 18 communities with data-center
  measures on the November ballot

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-09-27",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: New Jersey's Record Data Center Fine, Prince William County Ends By-Right Approval, and Palm Beach County Passes a Moratorium — Then Cuts Its Own Resident Task Force",
        "seo_title": "Week in review: NJ record fine, VA by-right ends, FL moratorium",
        "date": _dt.date(2026, 9, 27),
        "author": "GridWatch AI",
        "tags": [
            "week in review",
            "moratorium",
            "New Jersey",
            "Virginia",
            "Texas",
            "Tennessee",
            "Mississippi",
            "Florida",
            "water",
            "noise",
            "NDA",
            "community",
        ],
        "summary": (
            "This week New Jersey hit a Vineland data center with its largest-ever "
            "civil penalty over 62 unpermitted gas generators, Prince William "
            "County, Virginia ended by-right approval for new data centers "
            "countywide, and Texas's attorney general opened an investigation into "
            "hundreds of data centers that never answered a mandatory water-use "
            "survey. A Republican and a Democrat in Congress each introduced NDA-"
            "transparency bills the same week, Memphis-area residents filed two "
            "separate lawsuits against an xAI data center in one week, and Palm "
            "Beach County passed a year-long moratorium — then scrapped its own "
            "resident task force in favor of paid consultants. Plus: nine more "
            "communities paused or banned data centers in the past seven days."
        ),
        "body": """\
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. New Jersey hits a Vineland data center with its largest-ever fine — 62 generators had reportedly been running without a permit

**What happened:** New Jersey's Department of Environmental Protection fined
DataOne USA \\$1.07 million — described by multiple outlets as the state's
largest-ever civil penalty against a data center — for operating 62 natural
gas generators without required air permits at its Vineland facility,
according to [WHYY](https://whyy.org/) and the
[New Jersey Monitor](https://newjerseymonitor.com/).
[Tom's Hardware](https://www.tomshardware.com/) reported the state gave the
company a 45-day deadline to bring the generators into compliance or shut
them down, and that the same site had separately built an unpermitted
1.5-million-gallon fuel tank.

**Why it matters:** A fine this size is significant, but it only arrived
after 62 generators were already running — this is enforcement catching up
to a violation, not a permit process that caught it in advance. Vineland has
no data center moratorium of its own; the city's approach so far has been to
approve the project and then fine violations after the fact, which is a
fundamentally different tool than the pause-first approach dozens of other
communities have chosen this year.

**What to learn — zoning approval and equipment permits are separate
records:** A data center's zoning approval
typically references a specific site plan, and a separate air permit
(or exemption) covers each individual piece of combustion equipment like a
backup generator. A facility can hold a valid zoning approval while running
equipment that was never separately permitted, and that gap shows up in
state environmental agency records rather than at the zoning office. See
the full paper trail on [Vineland's project dossier](/projects.html).

*Sources: [WHYY, Sep 22](https://whyy.org/);
[New Jersey Monitor, Sep 22](https://newjerseymonitor.com/);
[Tom's Hardware, Sep 25](https://www.tomshardware.com/)*

---

### 2. Prince William County, Virginia — the country's largest data-center market — ends by-right approval countywide

**What happened:** The Prince William County Board of County Supervisors
voted to end by-right approval for new data center development across the
county, requiring a public hearing and board sign-off for projects that
previously could proceed under existing zoning alone, according to
[Virginia Business](https://virginiabusiness.com/) and
[NBC4 Washington](https://www.nbcwashington.com/).
[Data Center Dynamics](https://www.datacenterdynamics.com/) reported the
change overhauls the county's approval framework for future projects.

**Why it matters:** We explained the term "by-right" in
[last week's roundup](/blog/week-in-review-2026-09-20) when Gov. Spanberger
proposed ending it statewide above 25 megawatts. This week, Virginia's
single largest data-center jurisdiction did essentially the same thing on
its own, at the county level, ahead of any statewide law actually passing,
showing that a county board can close the by-right gap in its own zoning
code without waiting on the legislature.

**What to learn — a county can end by-right approval faster than a state
can pass a law, but pending applications are a separate question:**
Local zoning text amendments generally take effect on adoption unless the
ordinance says otherwise, but they don't automatically reach back to
applications already filed under the old rules. Whether such an amendment
covers projects already in the pipeline or only new filings is the
distinction that decided the
outcome in the Chatham County, North Carolina vested-rights case we
[covered last week](/blog/week-in-review-2026-09-20). See
[Prince William County's community page](/communities/prince-william-county-va.html)
and the [Virginia state page](/states/virginia.html).

*Sources: [Virginia Business, Sep 23](https://virginiabusiness.com/);
[NBC4 Washington, Sep 23](https://www.nbcwashington.com/);
[Data Center Dynamics, Sep 25](https://www.datacenterdynamics.com/)*

---

### 3. Texas's attorney general opens an investigation into hundreds of data centers that never answered a mandatory water-use survey

**What happened:** Attorney General Ken Paxton announced an investigation
into hundreds of Texas data centers — including facilities in Smith,
Tarrant, Potter and Randall counties — for failing to respond to a
state-mandated water-usage reporting survey, according to
[USA Today](https://www.usatoday.com/),
[KXAN Austin](https://www.kxan.com/) and the
[Washington Examiner](https://www.washingtonexaminer.com/).

**Why it matters:** This is a separate action from Gov. Abbott's TCEQ permit
freeze, which we covered in depth in
[our piece on the AI Force announcement](/blog/trump-ai-force-gop-split-2026)
— that story noted only 28% of Texas data centers had responded to the same
water survey. Paxton's investigation is what happens next when a mandatory
disclosure requirement goes mostly ignored: an enforcement referral, not
just a renewed request for data.

**What to learn — a "mandatory" disclosure requirement is only as strong as
the enforcement behind it:** Plenty of state and local rules require a
company to report water or power use, but the requirement often carries no
real penalty for simply not answering until, as in Texas, an attorney
general or agency decides to make an example of the non-responders.

*Sources: [USA Today, Sep 24](https://www.usatoday.com/);
[KXAN Austin, Sep 24](https://www.kxan.com/);
[Washington Examiner, Sep 24](https://www.washingtonexaminer.com/)*

---

### 4. A Republican and a Democrat in Congress each introduce data-center NDA bills the same week

**What happened:** Rep. Tom Barrett (R-MI) announced a bipartisan bill to
increase transparency and ban non-disclosure agreements tied to data center
deals, per [his own release](https://barrett.house.gov/), while Rep. Raja
Krishnamoorthi (D-IL) called for a ban on NDAs between data center
developers and government officials or agencies at any level, per
[his own release](https://krishnamoorthi.house.gov/).

**Why it matters:** NDAs between developers and local economic-development
authorities are exactly what residents in Effingham County, Georgia are
suing over right now, alleging officials kept OpenAI's "Project Camellia"
deal quiet under one — a dispute we covered in
[a dedicated piece](/blog/georgia-data-center-lawsuits-statesboro-effingham-2026)
this week. Seeing lawmakers from both parties target the same practice in
the same week suggests the Effingham fight isn't an isolated complaint; it's
becoming a live federal legislative target.

**What to learn — NDAs and open-records law:** Where NDAs on public deals
are not yet illegal, what they actually restrict depends on whether a
confidentiality agreement covers the project, what it covers, and whether
the state's open-records law creates an exception regardless of what the
NDA says.

*Sources: [Rep. Tom Barrett, Sep 24](https://barrett.house.gov/);
[Rep. Raja Krishnamoorthi, Sep 23](https://krishnamoorthi.house.gov/)*

---

### 5. Memphis-area residents file two separate lawsuits against an xAI data center in one week

**What happened:** Memphis residents sued xAI subsidiary "SpaceXAI" over
noise pollution from its Southaven, Mississippi data center, according to
[WREG](https://wreg.com/) and [Local Memphis](https://www.localmemphis.com/).
Days earlier, [WREG](https://wreg.com/) reported that the family of a worker
who died at the same SpaceXAI data center filed a separate \\$30 million
wrongful-death suit.

**Why it matters:** Two unrelated lawsuits against the same facility in the
same week — one from neighbors over noise, one from a worker's family over a
death on site — suggests that whatever review process the project went through did not anticipate either
kind of harm, operational or off-site.

**What to learn — noise limits are usually numeric:** Many local noise
ordinances set a specific decibel limit measured at the property line,
sometimes with stricter limits at night, rather than a vague "no
unreasonable noise" standard. Readings taken before a facility opens give
a baseline that is harder to dispute than complaints filed after the fact.
See our [health risk pages](/health-risks.html) for more on noise and other
health effects.

*Sources: [WREG, Sep 25](https://wreg.com/);
[Local Memphis, Sep 25](https://www.localmemphis.com/);
[WREG, Sep 23](https://wreg.com/)*

---

### 6. Palm Beach County passes a year-long data center moratorium — then scraps its own resident task force

**What happened:** Palm Beach County commissioners unanimously approved a
year-long moratorium on new hyperscale AI data centers, aimed in part at
deterring projects like the previously proposed "Project Tango," according
to [WPTV](https://www.wptv.com/) and the
[Palm Beach Post](https://www.palmbeachpost.com/). Days later,
[WPTV](https://www.wptv.com/) reported the county is scrapping the resident
task force it had set up on AI data centers and plans to hire paid
consultants instead.

**Why it matters:** A moratorium and a decision about who does the technical
analysis behind it are two different levers, and they can move in opposite
directions in the same week. Trading a volunteer resident body for paid
consultants isn't necessarily worse — consultants can bring expertise a
task force may lack — but it does change who is in the room, and it
removes residents' direct seat at the table.

**What to learn — who pays the consultants, and for what:** When a county
replaces a citizen board with hired consultants, the contract may be funded
by the county or by the developer (often through an escrow or reimbursement
arrangement), and the scope of work and any conflict-of-interest
disclosures set what the consultants examine before their findings shape a
vote. A moratorium buys time; it doesn't by itself guarantee residents a
role in how that time is used. See
[Palm Beach County's community page](/communities/palm-beach-county-fl.html)
and the full [moratorium tracker](/moratoriums.html).

*Sources: [WPTV, Sep 24](https://www.wptv.com/);
[Palm Beach Post, Sep 24](https://www.palmbeachpost.com/);
[WPTV, Sep 25](https://www.wptv.com/)*

---

### 7. Nine more communities moved on data centers this week

Beyond the stories above, at least nine more local governments acted on
data centers in the past seven days:

| Locality | State | Action | Duration / scope |
|--|--|--|--|
| LA County (unincorporated areas) | CA | Temporary ban | Interim |
| Pima County | AZ | Moratorium | 120 days |
| Anne Arundel County | MD | Moratorium, chosen over outright ban | 15 months |
| Baltimore County | MD | Moratorium extended | Through December 2027 |
| Buffalo | NY | Ban expected to pass Common Council | 2 years |
| Manatee County | FL | Moratorium advanced by commissioners | Under consideration |
| Oakland | CA | Moratorium clears key council hurdle | Under consideration |
| Chicago | IL | Mayor Johnson proposes moratorium | 12 months (proposed) |
| Denton | TX | First council hearing on a pause | Under consideration |

**What to learn — the proposed duration is itself a signal:** A 120-day pause (Pima County) buys a council time to hold a few
hearings; a 15-month pause chosen deliberately over a permanent ban (Anne
Arundel County) signals the board wants a real study period without
foreclosing approval later; an extension through a specific future date
(Baltimore County, to December 2027) sets exactly when the question
reopens.

*Sources: [ABC7 Los Angeles, Sep 20](https://abc7.com/) (LA County);
[AZ Luminaria, Sep 23](https://azluminaria.org/) (Pima County);
[The Baltimore Banner, Sep 22](https://www.thebaltimorebanner.com/)
(Anne Arundel County); [CBS News, Sep 22](https://www.cbsnews.com/)
(Baltimore County); [WGRZ, Sep 23](https://www.wgrz.com/) (Buffalo);
[Bradenton Herald, Sep 25](https://www.bradenton.com/) (Manatee County);
[The Oaklandside, Sep 23](https://oaklandside.org/) (Oakland);
[Axios, Sep 24](https://www.axios.com/) (Chicago);
[KERA News, Sep 24](https://www.kera.org/) (Denton)*

---

### What to watch next week

- **Vineland, NJ** — whether DataOne brings its 62 generators into
  compliance within NJDEP's 45-day deadline or is forced to shut them down
- **Prince William County, VA** — the first project to test the new
  by-right rules, and whether it was already in the pipeline before the vote
- **Texas** — how many of the "hundreds" of data centers under Paxton's
  investigation respond, and TCEQ's audit report due back to Gov. Abbott by
  October 19
- **Congress** — whether Rep. Barrett's and Rep. Krishnamoorthi's NDA bills
  attract co-sponsors from the other party beyond their own
- **Southaven, MS** — how xAI responds to the noise lawsuit and the
  wrongful-death suit, and whether either is consolidated or moves to
  discovery
- **Palm Beach County, FL** — who the county hires as consultants, and
  whether residents from the former task force get any formal role
- **Chicago, IL** and **Buffalo, NY** — whether Mayor Johnson's proposal and
  the Common Council's ban actually pass a floor vote

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-10-11",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: San Francisco Bans Data Centers in the Birthplace of AI, Texas's Own Utility Regulator Sues to Keep Data Center Locations Secret, and Memphis's Moratorium Vote Ends in a Brawl",
        "seo_title": "Week in review: SF data center ban, Texas PUC vs AG",
        "date": _dt.date(2026, 10, 11),
        "author": "GridWatch AI",
        "tags": [
            "week in review",
            "moratorium",
            "California",
            "Texas",
            "Tennessee",
            "North Carolina",
            "Georgia",
            "Virginia",
            "water",
            "transparency",
            "community",
        ],
        "summary": (
            "This week San Francisco and Oakland each passed 45-day data center "
            "moratoriums in the city where OpenAI, Anthropic, and most of the AI "
            "industry is headquartered, and Texas's own Public Utility Commission "
            "sued Attorney General Ken Paxton's office to keep data center "
            "location records secret. Memphis's council postponed its moratorium "
            "vote twice amid a meeting that ended in a physical altercation, "
            "Raleigh passed a six-month pause after activists asked for 32 months, "
            "Georgia and Virginia regulators cited data centers for environmental "
            "and permit violations, and a federal judge upheld Nashville's "
            "authority to pause a project near the city zoo. Plus: Denver7 counted "
            "nearly 500 U.S. communities that have now paused or banned data "
            "centers."
        ),
        "body": """\
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. San Francisco and Oakland each pass data center moratoriums — in the city where the AI industry itself is headquartered

**What happened:** The San Francisco Board of Supervisors passed a 45-day
moratorium on new data centers, which [Bloomberg](https://www.bloomberg.com/)
described as happening "in the hometown of AI," while
[CBS News](https://www.cbsnews.com/) reported Oakland's City Council approved
its own 45-day pause the same week. [The Oaklandside](https://oaklandside.org/)
reported Oakland's vote came amid broader local backlash to AI data center
growth, and other Bay Area cities were reported to be reviewing similar
policies.

**Why it matters:** San Francisco is where OpenAI, Anthropic, and a large
share of the companies driving data center demand are physically
headquartered. A 45-day pause doesn't block anything permanently, but the
symbolism is hard to miss: the industry's hometown joining the roughly 500
communities nationwide (see story 7) that have decided they need a timeout
before the next project gets approved.

**What to learn — a short pause is a tool, not a verdict:** 45 days is barely
enough time to hold one or two hearings, which means the real fight over
whether San Francisco and Oakland get a longer moratorium, a permanent
ordinance, or nothing at all is still ahead. See the full [moratorium tracker](/moratoriums.html) and the
[California state page](/states/california.html).

*Sources: [Bloomberg, Oct 7](https://www.bloomberg.com/);
[CBS News, Oct 7](https://www.cbsnews.com/);
[The Oaklandside, Oct 7](https://oaklandside.org/)*

---

### 2. Texas's own Public Utility Commission sues the state's attorney general to keep data center locations secret

**What happened:** The Texas Public Utility Commission sued Attorney General
Ken Paxton's office to block the release of data center location records,
according to the [Texas Tribune](https://www.texastribune.org/),
[KXAN Austin](https://www.kxan.com/) and
[Texas Scorecard](https://texasscorecard.com/). The outlets' headlines
describe a dispute over whether the records have to be disclosed; none of
them report who originally requested the locations or when a ruling is
expected.

**Why it matters:** We covered Paxton's office opening an investigation into
hundreds of Texas data centers that never answered a mandatory water-use
survey in [last month's roundup](/blog/week-in-review-2026-09-27). This week
a different arm of Texas state government — the utility regulator that is
supposed to oversee grid reliability — went to court specifically to keep
facility locations out of public view. Two state agencies pulling in
opposite directions on data center transparency in the same month is worth
watching regardless of how the suit resolves.

**What to learn — "confidential" is a legal category, not a given:** Utilities and regulators often claim location or
load data is protected as a trade secret or critical-infrastructure
information. That claim isn't automatically correct — many states have a
public-interest override or require the agency to justify the
withholding specifically, not categorically. Whether a refusal to disclose
a data center's location or power draw holds up depends on the specific
statute cited and whether it has been tested in court. See the
[Texas state page](/states/texas.html) and our [PUC directory](/puc.html).

*Sources: [Texas Tribune, Oct 6](https://www.texastribune.org/);
[KXAN Austin, Oct 9](https://www.kxan.com/);
[Texas Scorecard, Oct 8](https://texasscorecard.com/)*

---

### 3. Memphis's data center moratorium vote is postponed twice — the second time after a meeting ends in a physical altercation

**What happened:** The Memphis City Council's vote on a data center
moratorium ordinance, originally scheduled for Tuesday, was postponed twice
within the same week, according to
[localmemphis.com](https://www.localmemphis.com/) and
[FOX13 Memphis](https://www.fox13memphis.com/). After the second
postponement, [Tri-State Defender](https://tri-statedefender.com/) reported
"fists fly" among attendees and
[The Commercial Appeal](https://www.commercialappeal.com/) and
[Fox News](https://www.foxnews.com/) both described the meeting devolving
into chaos before it ended. Separately,
[localmemphis.com](https://www.localmemphis.com/) reported Shelby County's
own commission introduced a parallel moratorium ordinance covering the
unincorporated county.

**Why it matters:** A procedural postponement is routine; two postponements
in a week, one ending in a physical confrontation, is a sign the underlying
disagreement in Memphis — over an xAI-linked data center buildout that has
also drawn a wrongful-death suit and a noise lawsuit we covered in
[September's roundup](/blog/week-in-review-2026-09-27) — has outpaced the
council's ability to manage the room. A city and a county both drafting their
own ordinances at the same time also means two separate votes, not one.

**What to learn — which body has jurisdiction depends on the parcel:** A data center sited within city limits is governed by the
city council's zoning code; one in unincorporated county land answers to the
county commission instead, and the two bodies can move on completely
different timelines, as Memphis and Shelby County are doing right now. See
[Memphis's community page](/communities/memphis-tn.html) and the
[Tennessee state page](/states/tennessee.html).

*Sources: [localmemphis.com, Oct 6](https://www.localmemphis.com/);
[FOX13 Memphis, Oct 7](https://www.fox13memphis.com/);
[Tri-State Defender, Oct 7](https://tri-statedefender.com/);
[The Commercial Appeal, Oct 7](https://www.commercialappeal.com/)*

---

### 4. Raleigh passes a six-month data center moratorium — activists had asked for 32 months

**What happened:** The Raleigh City Council passed a six-month moratorium on
new data center approvals, according to
[WRAL](https://www.wral.com/) and the
[Raleigh News & Observer](https://www.newsobserver.com/).
[The Business Journals](https://www.bizjournals.com/) reported that
opposition groups had specifically asked the council for a 32-month pause,
and the city's own notice,
[published by the City of Raleigh](https://raleighnc.gov/), confirms the
adopted pause runs six months from enactment.

**Why it matters:** This is the gap between "a moratorium passed" and "the
moratorium residents wanted" made concrete with real numbers: six months
versus the 32 months activists requested, a more than five-to-one
difference. A headline that says a city "passed a moratorium" doesn't say
which side of that gap a council landed on.

**What to learn — duration is the key number in a moratorium:** The
specific number of months is set in the ordinance text, not the summary.
Raleigh's six months buys time for one planning cycle; a group asking for
32 months is asking for enough time to rewrite the zoning code entirely.
Those are different policies, even though both get reported as "a
moratorium." See the
[North Carolina state page](/states/north-carolina.html).

*Sources: [WRAL, Oct 6](https://www.wral.com/);
[Raleigh News & Observer, Oct 7](https://www.newsobserver.com/);
[The Business Journals, Oct 7](https://www.bizjournals.com/);
[City of Raleigh, Oct 8](https://raleighnc.gov/)*

---

### 5. Georgia fines two companies over "pop-up" power plant permits, and Virginia regulators cite a Google data center for sediment violations

**What happened:** Georgia regulators fined two companies a combined
\\$41,500 over permit violations tied to "pop-up" power plants built to
supply data centers, according to
[WSB-TV](https://www.wsbtv.com/) and the
[Atlanta Journal-Constitution](https://www.ajc.com/). Separately in
Virginia, state regulators cited a Google data center project in
Chesterfield County for what
[WRIC ABC 8News](https://www.wric.com/) reported as seven environmental
violations tied to sediment runoff, after
[Richmond Times-Dispatch](https://richmond.com/) first reported Google was
cited for the runoff days earlier.

**Why it matters:** Both are enforcement catching up after the fact, the
same pattern we flagged with New Jersey's record fine against a Vineland
data center [last month](/blog/week-in-review-2026-09-27): a facility
operates out of compliance for a period before a state agency issues a
citation or fine. A \\$41,500 fine against a project representing hundreds of
millions in capital spending is not, on its own, much of a deterrent —
whether it changes behavior depends on whether the violation gets fixed, not
just fined.

**What to learn — a facility's environmental record is split across more
than one agency, and each keeps its own log:** An air or power-generation
permit violation (Georgia's case) and a stormwater/sediment-control
violation (Virginia's case) are enforced by different divisions, often under
different statutes, even at the same company. A complete compliance
picture for a project generally means records from each relevant division
separately; the zoning office's file shows neither. See the [Georgia](/states/georgia.html) and
[Virginia](/states/virginia.html) state pages.

*Sources: [WSB-TV, Oct 6](https://www.wsbtv.com/);
[Atlanta Journal-Constitution, Oct 8](https://www.ajc.com/);
[WRIC ABC 8News, Oct 9](https://www.wric.com/);
[Richmond Times-Dispatch, Oct 6](https://richmond.com/)*

---

### 6. A federal judge dismisses a developer's lawsuit over Nashville's handling of a data center near the zoo

**What happened:** A federal judge dismissed a lawsuit DC Blox had filed
challenging Metro Nashville's actions on a proposed data center project near
the Nashville Zoo, according to [WSMV](https://www.wsmv.com/) and
[Axios](https://www.axios.com/). [The Center Square](https://www.thecentersquare.com/)
reported the company said it plans to amend its complaint and continue
pursuing the case rather than drop it.

**Why it matters:** A developer suing over a moratorium or a permit denial
is one of the more common pressure tactics communities face once they pause
or reject a project, and this is a data point in the other direction: a
court sided with the city's authority to act, at least on this round of
claims. It's not the end of the case — DC Blox is reportedly amending its
complaint — but it is evidence that a moratorium ordinance, drafted
carefully, can survive a legal challenge.

**What to learn — "the developer will just sue" is a real risk, but not an
automatic loss:** Communities often hear that passing a moratorium or
denying a permit invites an unwinnable lawsuit. Nashville's result (so far)
and the dismissal of a similar developer challenge to North Carolina's
Chatham County ban we covered [in September](/blog/week-in-review-2026-09-20)
both suggest a well-drafted ordinance, grounded in the locality's actual
zoning authority, has a real chance of holding up. See
[Nashville's community page](/communities/nashville-tn.html).

*Sources: [WSMV, Oct 7](https://www.wsmv.com/);
[Axios, Oct 8](https://www.axios.com/);
[The Center Square, Oct 8](https://www.thecentersquare.com/)*

---

### 7. Nearly 500 communities nationwide have now paused or banned data centers

Beyond the stories above, [Denver7](https://www.denver7.com/) reported this
week that Denver's own advisory-group move on data centers makes it "part of
a growing trend" it counted at nearly 500 U.S. communities that have paused
or banned data center development. A sample of what moved in just the past
seven days:

| Locality | State | Action | Duration / scope |
|--|--|--|--|
| Lexington-Fayette | KY | Moratorium extended | Until October 2027 |
| Manatee County | FL | Moratorium approved | 12 months |
| Cheyenne and Arapaho Tribes | OK | Tribal ban enacted | 3 years |
| Easthampton | MA | Moratorium approved | 18 months |
| Brownsville | TX | Moratorium, first vote | Under consideration |
| Niles Township | IN | Moratorium approved | Under consideration |

**What to learn — extensions are their own kind of signal:** Lexington
didn't just pass a pause, it extended one it already had, out to a specific
date two years away — a sign the council still doesn't consider its original
review finished. For any community with a moratorium on the books, the
date it's set to expire (or an extension before that date) marks when the
real decision gets made. See
the full [moratorium tracker](/moratoriums.html) for all tracked
jurisdictions and their expiration dates.

*Sources: [Denver7, Oct 7](https://www.denver7.com/);
[Lexington Herald Leader, Oct 7](https://www.kentucky.com/) and
[WKYT, Oct 8](https://www.wkyt.com/) (Lexington-Fayette);
[WUSF, Oct 9](https://www.wusf.org/) and
[Florida Politics, Oct 8](https://floridapolitics.com/) (Manatee County);
[News 9, Oct 4](https://www.news9.com/) and
[KOSU, Oct 5](https://www.kosu.org/) (Cheyenne and Arapaho Tribes);
[Daily Hampshire Gazette, Oct 8](https://www.gazettenet.com/) (Easthampton)*

---

### What to watch next week

- **San Francisco and Oakland, CA** — whether either city moves from a
  45-day pause to a longer moratorium or permanent ordinance before it
  lapses
- **Texas** — how the PUC's suit against Paxton's office over data center
  records plays out, and whether it's resolved before TCEQ's audit report
  due back to Gov. Abbott
- **Memphis, TN** — whether the city council and Shelby County's commission
  both reach a vote on their separate moratorium ordinances, and whether
  either passes
- **Raleigh, NC** — what the city does with its six months, and whether
  opposition groups keep pushing for a longer pause before it expires
- **Nashville, TN** — whether DC Blox's amended complaint survives a second
  motion to dismiss
- **Lexington-Fayette, KY** — what the council's zoning review produces
  before the extended moratorium's October 2027 deadline

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-10-18",
        "art": "review",
        "section": "stories",
        "title": "Week in Review: Oregon's Governor Pauses Data Center Permits Statewide, Milwaukee Bans New Ones for a Year, and a $3 Billion Massachusetts Project Dies on a Technicality",
        "seo_title": "Week in review: Oregon permit pause, Milwaukee ban",
        "date": _dt.date(2026, 10, 18),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Oregon", "Wisconsin", "Texas", "Tennessee", "Massachusetts", "New Jersey", "West Virginia", "water", "community"],
        "summary": "Oregon Gov. Tina Kotek ordered state regulators to stop issuing air and water permits for new data centers until mid-2027, and Milwaukee's Common Council unanimously passed its own one-year moratorium. In Texas, Hood County commissioners rejected a developer's settlement offer and permit appeal despite an explicit threat of a lawsuit, while in Massachusetts, a Planning Board quietly killed a $3-4 billion data center campus by refusing to extend a permit the developer let lapse. Plus: Memphis and Shelby County both advance competing moratorium ordinances, a month-old New Jersey diesel spill still hasn't drawn a fine, and West Virginia's governor strikes a deal to relocate a rare 200-tree chestnut grove instead of clearing it.",
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one.

---

### 1. Oregon's governor orders a statewide pause on data center environmental permits — but says she can't go further than that

**What happened:** Gov. Tina Kotek directed the Oregon Department of
Environmental Quality to stop processing and issuing air and water permits
for new or expanded data centers until July 1, 2027, according to
[OPB](https://www.opb.org/), [KPTV](https://www.kptv.com/) and the
[Oregon Capital Chronicle](https://oregoncapitalchronicle.com/). The pause,
issued in an Oct. 9 letter to DEQ Director Leah Feldon, also covers
municipalities seeking to modify wastewater permits to handle data center
discharge. Kotek's office told reporters that Oregon law does not give her
the authority to impose a true statewide moratorium on private land without
the Legislature acting — her pause only reaches the permits her own
executive branch issues.

**Why it matters:** This is the broadest state-level permitting freeze
we've covered, and it followed a narrower September order that paused data
center requests on state-owned land only. [Oregon Rural Action](https://www.opb.org/)
said the new pause could affect a proposed Amazon hyperscale facility in
Boardman; Amazon called the move disappointing and said it could cost the
state jobs and investment. Both candidates in Oregon's governor's race,
Kotek and Republican Christine Drazan, say they support some form of
moratorium — meaning the fight here isn't really over whether to act, but
over how far an executive can act without the Legislature.

**What to learn — an executive order is only as strong as the authority
behind it:** Kotek's own office is the one saying she can't ban data
centers on private land by herself. Which specific permits or approvals an
order freezes is the key detail, because "pause" can mean anything from a
total halt to a narrow hold on one agency's paperwork. Oregon's Data Center
Advisory Committee is taking public comment on its preliminary
recommendations through Oct. 24. See the
[moratorium tracker](/moratoriums.html) and the
[Oregon state page](/states/oregon.html).

*Sources: [OPB, Oct 13](https://www.opb.org/);
[KPTV, Oct 13](https://www.kptv.com/);
[Oregon Capital Chronicle, Oct 13](https://oregoncapitalchronicle.com/)*

---

### 2. Milwaukee's Common Council unanimously passes a one-year data center moratorium

**What happened:** The Milwaukee Common Council voted unanimously to adopt
a one-year moratorium on new data center construction and expansion,
according to [Urban Milwaukee](https://urbanmilwaukee.com/) and
[Hoodline](https://hoodline.com/). The pause runs for one year or until the
city finishes new zoning rules defining data centers, whichever comes
first, and state law would let the city extend it up to six more months
"if absolutely necessary." Developers can still seek a site-specific
planned-development rezoning, which requires its own public hearings.

**Why it matters:** [Urban Milwaukee](https://urbanmilwaukee.com/) traces
the push to a fight over a proposed 19,000-square-foot data center inside a
redevelopment of a vacant Midtown Center Walmart; after sustained public
opposition, the computing component was dropped from that project entirely
before the citywide moratorium even passed. That is the sequence worth
noting — organized opposition to one specific proposal is what produced a
citywide policy, not the other way around.

**What to learn — citywide rules can grow out of a single site fight:**
Milwaukee's moratorium didn't start as a citywide campaign; it started as
neighbors objecting to one redevelopment plan. The record built in that one
dispute preceded the council's general ordinance. See the
[Wisconsin community page for Milwaukee](/communities/milwaukee-wi.html)
and the [moratorium tracker](/moratoriums.html).

*Sources: [Urban Milwaukee, Oct 13](https://urbanmilwaukee.com/);
[Hoodline, Oct 13](https://hoodline.com/)*

---

### 3. Hood County, Texas commissioners reject a developer's settlement offer — and its permit appeal — despite an explicit threat of a lawsuit

**What happened:** Hood County commissioners voted 3-1 to reject a
settlement proposal from Comanche Circle developer Sailfish Investors, then
voted unanimously to deny the company's appeal of its own permit
applications, according to [KERA News](https://www.kera.org/) and
[The Cool Down](https://www.thecooldown.com/). The rejected settlement
would have shrunk the project's footprint from roughly 2,523 acres to about
1,375 acres in exchange for commitments on setbacks, cooling methods, light
pollution and road repairs. In an Oct. 1 email to county officials first
reported by KERA, Sailfish founder Ryan Hughes warned that rejecting the
deal could lead to a lawsuit and a larger project built with fewer
restrictions. After the vote, Hughes said he was ready for "the fight that
would ensue."

**Why it matters:** This is a county commission turning down a
developer's own stated alternative to litigation, in writing, immediately
before the vote. Hood County has already been sued twice by data center
developers this year, and two earlier attempts by its commissioners to pass
a moratorium failed after a state lawmaker warned they were acting outside
their authority — in Texas, counties generally lack the zoning power cities
have. Commissioners here are navigating a case where saying no is a real
legal risk, not a bluff, and they still said no.

**What to learn — a developer's threat to sue over a *smaller* version of
their own project is a negotiating position, not a fact about the law:** A
threat framed as "we'll build something bigger and worse if you don't take
this deal" is still just a prediction about the next move, not a legal
consequence of this one. What a local body can do in response depends on
its authority, and in Texas that depends heavily on whether it is a city
or a county. See the
[Texas community page for Hood County](/communities/hood-county-tx.html)
and [last month's roundup on developer lawsuits](/blog/data-center-developer-lawsuits-moratorium-bans-2026).

*Sources: [KERA News, Oct 13](https://www.kera.org/);
[The Cool Down, Oct 14](https://www.thecooldown.com/)*

---

### 4. Memphis and Shelby County advance two separate, competing moratorium ordinances in the same week

**What happened:** The Memphis City Council voted 7-5 to postpone its data
center moratorium ordinance to Oct. 20, its third delay since the chaotic
meeting we covered [last week](/blog/week-in-review-2026-10-11), according
to [Action News 5](https://www.actionnews5.com/). Separately, the Shelby
County Commission — a different body covering only unincorporated county
land — passed its own, narrower 12-month moratorium on first reading in a
5-4 vote with four commissioners abstaining, according to the
[Memphis Flyer](https://www.memphisflyer.com/) and
[FOX13 Memphis](https://www.fox13memphis.com/). County Attorney Greg Barnes
confirmed the county's version would only reach unincorporated areas, not
the city. Opponents on the commission questioned why a pause was needed
when, as County Director Ragsdale noted, no data center permits are
currently pending in the county.

**Why it matters:** Two governing bodies, two different ordinances, two
different timelines, covering two different pieces of the same county —
this is the jurisdictional split we flagged as a teaching point last week,
playing out in real time. A resident following "the Memphis data center
fight" actually has to follow both votes separately to know whether a
given parcel is covered.

**What to learn — an ordinance that passes "first reading" has two more
votes to go:** Tennessee county ordinances require three separate readings
before taking effect, and the Shelby County measure's 5-4 margin with four
abstentions means it could still fail on a later reading. A multi-reading
ordinance has not passed until it clears its final vote; the
[Shelby County ordinance's next scheduled stop is Oct. 21](https://www.memphisflyer.com/).
See [Memphis's community page](/communities/memphis-tn.html).

*Sources: [Action News 5, Oct 13](https://www.actionnews5.com/);
[Memphis Flyer, Oct 12](https://www.memphisflyer.com/);
[FOX13 Memphis, Oct 12](https://www.fox13memphis.com/)*

---

### 5. A Massachusetts Planning Board kills a $3-4 billion data center project by simply declining to extend its permit

**What happened:** The Westfield, Massachusetts Planning Board voted
unanimously not to extend developer Servistar Realties' special permit for
a 150-plus-acre data center campus, effectively ending a project the
company had pursued since 2019, according to the
[Boston Globe](https://www.bostonglobe.com/) and
[Connecticut Public](https://www.ctpublic.org/). Board members cited a lack
of progress since the permits were first approved in 2021: Servistar never
purchased the land, let its LLC status expire in late 2024, and never
recorded its special permit with the Hampden County Registry of Deeds. The
developer's representative blamed delays on state data center tax
incentives that Gov. Maura Healey froze applications for over the summer.
Servistar can appeal within 20 days.

**Why it matters:** No council vote banned this project — a board simply
declined to give an inactive permit more time, and a $3-4 billion campus
died on paperwork. Westfield also has a citywide one-year data center
moratorium in effect; City Councilor Kristen Mello noted a developer is
free to try again once it expires next July, but said any new proposal
would need stronger water-supply protections than this one had.

**What to learn — approvals can expire:** An approval from years ago can
quietly lapse if a developer never acts on it — and a planning board that
won't extend it is functionally the same as a denial, without ever holding
a vote that looks like one. Whether an old approval is still live depends
on its permit's expiration clause and when it falls due. See [our hidden-water-cost explainer](/blog/hidden-water-cost)
for the kind of water-supply language Westfield's councilor says the next
version will need.

*Sources: [Boston Globe, Oct 14](https://www.bostonglobe.com/);
[Connecticut Public, Oct 14](https://www.ctpublic.org/)*

---

### 6. New Jersey's largest data center fuel spill still hasn't drawn a fine, a month later

**What happened:** Equinix told [W.Media](https://w.media/) it is still
finalizing a full incident report on the roughly 5,000-to-5,500-gallon
diesel spill at its NY2 facility in Secaucus, first reported in September.
Equinix now attributes the spill to a mechanical failure of two valves
during routine fuel filtration, after Secaucus's mayor initially described
it as a "computer glitch." New Jersey DEP said the diesel reached a small
tributary of Anderson Creek but stayed contained short of the Hackensack
River; crews recovered about 3,500 of the estimated gallons released. As of
the most recent reporting, the state had not issued any fine or enforcement
action against the company.

**Why it matters:** Rep. Nellie Pou called it the largest data
center-related fuel spill on record in New Jersey and gave NJDEP an Oct. 9
deadline to respond with a full accounting. A month after the spill and
roughly a week past that deadline, the public record still consists of the
company's own evolving explanation and no stated penalty — the same
enforcement-catches-up-later pattern we flagged with
[Vineland's fine](/blog/vineland-dataone-fine-order-2026) and with Georgia
and Virginia's citations [last week](/blog/week-in-review-2026-10-11).

**What to learn — "diesel backup generator" means there's a fuel tank, and
fuel tanks can leak:** Every data center of any size keeps diesel on hand for
backup power, which means every data center of any size is a potential
spill site, not just an electricity user. Tank capacity, containment
design, and notification rules (who must be told, and how fast, if a tank
fails) govern that risk.
See the [New Jersey state page](/states/new-jersey.html).

*Sources: [W.Media, Oct 12](https://w.media/)*

---

### 7. Also this week: a chestnut grove gets a reprieve, and three more moratoriums move

Beyond the stories above, West Virginia Gov. Patrick Morrisey announced a
deal to relocate — rather than clear — a roughly 200-tree grove of
blight-surviving American chestnuts at the former Clements State Tree
Nursery in Mason County, with developer Nscale funding the move, according
to [Cybernews](https://cybernews.com/) and [Gadget Review](https://www.gadgetreview.com/).
The grove sat on land slated for an Anthropic-linked data center campus;
arborists are expected to relocate the trees during the 2027 dormant
season. A sample of three more actions still in motion:

| Locality | State | Action | Status |
|--|--|--|--|
| Charlotte | NC | Moratorium extension | Council vote set for Oct. 26; current 150-day pause expires Nov. 5 |
| Minneapolis | MN | Moratorium nearing expiration | Runs through Nov. 21; permanent zoning due the same month |
| Dover | DE | First-in-state pause advances | City committee sent an 18-month pause to the full council |

**What to learn — "relocation" is a negotiated outcome, not a default
protection:** Nothing in federal or West Virginia law required Nscale to
move these trees rather than clear them; the commitment came from public
pressure plus a governor's announcement, the same kind of negotiated
mitigation seen elsewhere on noise limits or water caps. See the [moratorium tracker](/moratoriums.html) for
every jurisdiction's status and deadline.

*Sources: [Cybernews, Oct 11](https://cybernews.com/);
[Gadget Review, Oct 11](https://www.gadgetreview.com/)*

---

### What to watch next week

- **Memphis, TN** — the City Council's third-scheduled vote on Oct. 20, and
  whether Shelby County's moratorium survives its second and third
  readings
- **Charlotte, NC** — the Oct. 26 council vote on extending its moratorium
  by up to 11 months before the current pause expires Nov. 5
- **Hood County, TX** — whether Sailfish Investors follows through on
  litigation after its settlement and appeal were both rejected
- **Secaucus, NJ** — whether NJDEP issues a fine now that Rep. Pou's Oct. 9
  deadline has passed
- **Oregon** — what comes out of the Data Center Advisory Committee's
  public comment period, open through Oct. 24
- **Minneapolis, MN** — whether the City Council finalizes permanent data
  center zoning before its moratorium lapses Nov. 21

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-11-29",
        "art": "review",
        "section": "stories",
        "title": (
            "Week in Review: Texas Unfreezes 1,800 Permits Before Its New "
            "Governor Arrives, Georgia Voters Force a First-Ever Referendum, "
            "and Nashville's Moratorium Runs Out the Same Week a Zoo Fight "
            "Reignites"
        ),
        "seo_title": "Texas permit rush, Coweta referendum: week in review",
        "date": _dt.date(2026, 11, 29),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Texas", "Georgia",
                 "Tennessee", "Illinois", "West Virginia", "Hawaii",
                 "referendum", "community", "pollution", "zoning"],
        "summary": (
            "Texas regulators resumed data center environmental permitting "
            "on Nov. 16 — weeks before Governor-elect Gina Hinojosa, who "
            "campaigned on keeping the pause, takes office — while Cameron "
            "County commissioners separately rejected a tax break for the "
            "same company's project. In Coweta County, Georgia, more than "
            "14,000 petition signatures forced what may be the state's "
            "first-ever citizen referendum on a data center. Nashville's "
            "data center moratorium expires Dec. 1 just as the fight over a "
            "project near the zoo flares back up; Bloomington, Illinois "
            "extended its own pause rather than let it lapse. Plus: a "
            "Sierra Club analysis puts a Mason County, West Virginia "
            "campus among the dirtiest data center projects in the "
            "country, and Hawaii County's proposed ban keeps stalling on "
            "how to even define a data center."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one. This week's roundup
runs from a governor's office in Austin to a Planning Commission in Hilo,
and it's a reminder that "the pause" and "the ban" are rarely single, simple
things — they're usually several different tools, held by several different
bodies, running on several different clocks.

---

### 1. Texas unfreezes 1,800 data center permits — weeks before a governor who promised to keep them frozen takes office

**What happened:** The Texas Commission on Environmental Quality (TCEQ)
received notice from Governor Greg Abbott's office on Nov. 13 and resumed
reviewing data center environmental permits on Nov. 16, according to
[Data Center Dynamics](https://www.datacenterdynamics.com/) and
[CBS Austin](https://cbsaustin.com/). Abbott had ordered TCEQ to stop issuing
new data center permits in September, pending a review of the industry's
strain on the grid, according to the
[Texas Tribune](https://www.texastribune.org/). The notice ending the pause
did not disclose the review's findings. The first permit issued after the
restart was a major air permit for Elon Musk's planned $24 billion
gas-powered data center at Starbase, near Brownsville, reported by
[NPR](https://www.npr.org/) and the
[Houston Chronicle](https://www.houstonchronicle.com/), which separately
found in an exclusive that some developers kept building through the pause
anyway. The timing is the story: Abbott lost re-election to Democrat Gina
Hinojosa, who said on the campaign trail she'd keep permits frozen until the
Legislature passes new data center rules, according to
[Newsweek](https://www.newsweek.com/). The restart came about six weeks
before her January inauguration, which is why
[Tom's Hardware](https://www.tomshardware.com/) and the
[El Paso Times](https://www.elpasotimes.com/) both described developers as
racing to get permits filed before she can act on them.

**Why it matters:** This is not the same freeze we covered on this blog in
August — that one was an [ERCOT interconnection queue
freeze](/blog/texas-ercot-queue-freeze-2026) covering roughly 474 GW of
requests, and it is still in place; ERCOT's own grid-impact audit isn't due
to the Public Utility Commission until Dec. 10. What lifted this week was a
second, separate TCEQ pause on environmental permits. Outlets that described
"Texas reopening for data centers" this week were, almost without exception,
only describing the second one.

**What to learn — two overlapping freezes from two different agencies are
separate stories:** A headline that says only "Texas paused data centers"
doesn't say which pause a given story is about — the interconnection queue freeze
(ERCOT/PUC, still active, audit due Dec. 10) or the environmental permit
freeze (TCEQ, lifted Nov. 16). They move on different clocks, answer to
different agencies, and a story about one lifting says nothing about the
other. Separately, Cameron County commissioners voted to reject a proposed
property-tax abatement for that same Starbase project days before the state
approved its air permit, according to the
[San Antonio Express-News](https://www.expressnews.com/) — a reminder that
a state air permit and a local tax incentive are two different levers held
by two different governments, and a company can win one while losing the
other in the same week. See our [ERCOT queue explainer](/blog/ercot-queue-explainer)
and the [Texas state page](/states/texas.html).

*Sources: [Data Center Dynamics](https://www.datacenterdynamics.com/);
[CBS Austin](https://cbsaustin.com/);
[Texas Tribune](https://www.texastribune.org/);
[NPR](https://www.npr.org/);
[Houston Chronicle](https://www.houstonchronicle.com/);
[Newsweek, Nov 28](https://www.newsweek.com/);
[Tom's Hardware](https://www.tomshardware.com/);
[El Paso Times](https://www.elpasotimes.com/);
[San Antonio Express-News, Nov 27](https://www.expressnews.com/)*

---

### 2. Coweta County, Georgia: 14,000 signatures force what may be the state's first data center referendum

**What happened:** Coweta County commissioners voted 3-2 in April to rezone
more than 800 acres for Project Sail, a roughly $17 billion data center
campus to be developed by Prologis. More than 14,000 residents have since
signed a petition invoking Georgia's constitutional "home rule" provision to
force a countywide vote both overturning that approval and banning future
data centers under the county's zoning code, according to the
[Atlanta Journal-Constitution](https://www.ajc.com/) and
[WSB-TV](https://www.wsbtv.com/), which both reported it could be the first
time Georgia voters have used a home-rule petition specifically to stop a
data center. WSB-TV reported the county was still working out the exact
election date as of this week.

**Why it matters:** Most of the moratorium and ban fights we cover are
decided by an elected board — a county commission, a city council, a town
board. Coweta is different: if the petition clears its legal threshold,
voters themselves, not their representatives, get the final say on a
project their own commissioners already approved.

**What to learn — a home-rule referendum is a real tool in some states, but
it has a real, often high, signature bar:** Georgia's constitution lets
citizens force a public vote on certain county actions through a home-rule
petition — a mechanism distinct from, and harder to use than, simply showing
up to a commission meeting. States with an equivalent provision set their
own signature thresholds and deadlines; 14,000 signatures is what it took here, and that number isn't
transferable to a smaller county with fewer registered voters. See the
[Georgia state page](/states/georgia.html), our earlier piece on
[the lawsuits piling up against Georgia data centers](/blog/georgia-data-center-lawsuits-statesboro-effingham-2026),
and the [community page for Coweta County](/communities/coweta-county-ga.html).

*Sources: [Atlanta Journal-Constitution, Nov 25](https://www.ajc.com/);
[WSB-TV](https://www.wsbtv.com/)*

---

### 3. Nashville's data center moratorium expires Dec. 1 — the same week the fight over the zoo project reignites

**What happened:** Nashville's Metro Council unanimously passed a temporary
data center moratorium on July 21, running until Dec. 1, after opposition
grew to a proposed DC Blox data center near the Nashville Zoo. That
moratorium expires this week, and the underlying fight is back in the news,
according to the [Tennessean](https://www.tennessean.com/), the
[Nashville Banner](https://nashvillebanner.com/) and the
[Chattanooga Times Free Press](https://www.timesfreepress.com/). A top city
zoning official had already said earlier this year that the moratorium
doesn't reach the DC Blox project itself, because it was filed before the
pause took effect — DC Blox has since sued the city over the moratorium,
and the zoo filed its own zoning appeal, reporting from
[Axios Nashville](https://www.axios.com/) and [WPLN](https://wpln.org/)
shows. Mayor Freddie O'Connell has also advanced separate legislation that
would let Metro Council use eminent domain on land next to the zoo.

**Why it matters:** Dec. 1 is a hard deadline, not a soft one — Metro
doesn't have standing data center zoning rules to fall back on once the
moratorium lapses, which is exactly the gap a temporary pause is supposed to
give a city time to fill before it runs out.

**What to learn — a moratorium that's about to expire doesn't automatically
cover the project that provoked it:** Nashville's pause was written in
response to the DC Blox/zoo dispute, but because that project was already
filed before the ordinance passed, the moratorium never actually stopped
it — only litigation, a zoning appeal, or a new eminent-domain fight can.
Whether a moratorium reaches a specific project depends on whether that
project was already in the pipeline when the pause started. See the
[Tennessee state page](/states/tennessee.html), the
[community page for Nashville](/communities/nashville-tn.html), and the
[moratorium tracker](/moratoriums.html).

*Sources: [Tennessean, Nov 25](https://www.tennessean.com/);
[Nashville Banner, Nov 25](https://nashvillebanner.com/);
[Chattanooga Times Free Press, Nov 27](https://www.timesfreepress.com/);
[Axios Nashville](https://www.axios.com/);
[WPLN](https://wpln.org/)*

---

### 4. Bloomington, Illinois extends its data center moratorium rather than let it lapse

**What happened:** Bloomington's City Council passed a six-month data
center moratorium in late May, covering projects of 5 megawatts or more,
set to expire around the end of November. The city's Planning Commission
recommended extending it by a year at a Nov. 17 hearing, according to
[NPR Illinois](https://www.nprillinois.org/); the City Council then took up
the moratorium's fate before the expiration date, with
[WGLT](https://www.wglt.org/) reporting the council voted to extend the
pause further than the Planning Commission had recommended. Either way,
Bloomington chose to keep its data center rules frozen rather than let them
run out with nothing in their place.

**Why it matters:** A moratorium that's allowed to simply expire reverts a
city to whatever zoning code existed before anyone thought to write
data-center-specific rules — which, in most places, means no rules at all.
Choosing to extend rather than let the clock run out is itself the policy
decision.

**What to learn — a planning commission's recommendation and a city
council's final vote are not the same thing, and they can land on different
numbers:** Bloomington's advisory Planning Commission proposed one length
of extension; the elected City Council, which actually has the authority to
adopt it, is the body whose vote counts. An advisory recommendation can be
a useful signal of where a council is headed, but it isn't the
ordinance. See the [Illinois state page](/states/illinois.html)
and the [community page for Bloomington](/communities/bloomington-il.html).

*Sources: [NPR Illinois, Nov 17](https://www.nprillinois.org/);
[WGLT](https://www.wglt.org/)*

---

### 5. Mason County, West Virginia: a Sierra Club analysis names an AI campus among the dirtiest in the country

**What happened:** A Sierra Club analysis released this month classifies
the likely on-site carbon emissions from a planned power-and-data-center
complex in Mason County among the dozen dirtiest data center projects in
the United States, according to the group's West Virginia chapter and
reporting that followed from [West Virginia Watch](https://westvirginiawatch.com/),
[the Register-Herald](https://www.register-herald.com/) and the
[Bluefield Daily Telegraph](https://www.bdtonline.com/). The campus — built
around what's described as a biomass-fueled power plant with carbon capture,
a hydrogen facility and a data center complex — holds a state air permit
application putting projected hazardous air pollutants at 24 tons a year.
Separately, nearby residents have reported flooding tied to site
construction, and West Virginia's environmental regulator issued an
enforcement order over erosion controls that were never installed.

**Why it matters:** Most of what residents learn about a project's
emissions comes from the developer's own permit application, filtered
through a regulator with limited staff. An outside analysis — even an
advocacy group's — that actually ranks a project against others nationally
gives a community a comparison point no single state permit filing provides
on its own.

**What to learn — an advocacy group's ranking is not a government
finding:** A Sierra Club ranking is an advocacy organization's own
analysis, not an official determination. The underlying air-permit numbers
it draws on are public filings with the state regulator, and a national
comparison is something no single county's permit record provides by
itself. Separately,
the flooding complaints are a reminder that a facility doesn't need a
finished building to start affecting its neighbors — erosion during site
work is itself an enforceable violation, and the enforcement order here
came from the state regulator, not from a lawsuit. See the
[West Virginia state page](/states/west-virginia.html) and the [community page for Mason County](/communities/mason-county-wv.html).

*Sources: [West Virginia Watch](https://westvirginiawatch.com/);
[Register-Herald, Nov 27](https://www.register-herald.com/);
[Bluefield Daily Telegraph, Nov 27](https://www.bdtonline.com/)*

---

### 6. Hawaii County's data center ban keeps stalling on a single question: what counts as a data center?

**What happened:** A Hawaii County Council member introduced Bill 170
months ago to amend the Big Island's zoning code so that large, mainland-style
AI data centers would be banned countywide, separate from the ordinary
"data processing facilities" the code already allows. The bill is still
tied up in committee review, with the Windward Planning Commission having
deferred action because members felt the bill's definition of "data center"
wasn't precise enough, according to [Civil Beat](https://www.civilbeat.org/),
[Hawaii Public Radio](https://www.hawaiipublicradio.org/) and the
[Honolulu Star-Advertiser](https://www.staradvertiser.com/). Testimony has
raised a specific worry: that a loosely written definition could
accidentally sweep in essential telecommunications facilities alongside the
hyperscale campuses the bill is actually aimed at.

**Why it matters:** An outright ban sounds like the simplest tool available
to a community — but "ban data centers" only works if the ordinance says,
precisely, what a data center is. A definition that misses either bans
things nobody intended to touch or leaves a loophole wide enough for the
exact project the ban was aimed at.

**What to learn — a ban's definition section decides what it covers:**
Language like "facility that houses computing equipment" or "high
electrical load" can also describe infrastructure besides the hyperscale
campus everyone's picturing: a phone company's switching station, a
hospital's server room, a water utility's SCADA building. Hawaii County's
monthslong delay isn't a sign the ban is failing; it's what happens when a
planning commission checks a draft against cases its sponsors hadn't
considered. See
the [Hawaii state page](/states/hawaii.html).

*Sources: [Civil Beat](https://www.civilbeat.org/);
[Hawaii Public Radio](https://www.hawaiipublicradio.org/);
[Honolulu Star-Advertiser](https://www.staradvertiser.com/)*

---

### What to watch next week

- **Texas** — whether ERCOT's grid-impact audit, due to the Public Utility
  Commission on Dec. 10, reopens the *interconnection* freeze question even
  as the environmental-permit freeze stays lifted
- **Cameron County, TX** — whether SpaceX pursues its Starbase project
  without the local tax abatement commissioners rejected
- **Coweta County, GA** — when the home-rule referendum is actually
  scheduled, and whether the petition's signatures clear the legal
  threshold to put it on the ballot
- **Nashville, TN** — what, if anything, Metro Council puts in place before
  or after the moratorium's Dec. 1 expiration
- **Bloomington, IL** — the exact length of the City Council's final
  extension, once local coverage confirms the vote
- **Hawaii County** — whether the Leeward Planning Commission reaches a
  cleaner definition than the Windward Commission did, and whether Bill 170
  reaches a full Council vote

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
    {
        "id": "week-in-review-2026-12-06",
        "art": "review",
        "section": "stories",
        "title": (
            "Week in Review: Denton Passes the Data Center Moratorium It "
            "Promised in August, Vineland Neighbors Sue Over 'Jet-Engine' "
            "Noise, and Georgia Tightens Zoning the Same Week Google "
            "Announces $17 Billion"
        ),
        "seo_title": "Denton's moratorium, Vineland noise suit: week in review",
        "date": _dt.date(2026, 12, 6),
        "author": "GridWatch AI",
        "tags": ["week in review", "moratorium", "Texas", "New Jersey",
                 "Georgia", "New Hampshire", "Alabama", "Wisconsin",
                 "Florida", "lawsuit", "zoning", "community"],
        "summary": (
            "Denton, Texas unanimously passed the 90-day data center "
            "moratorium its council had set a Dec. 2 deadline for back in "
            "August, citing water and power strain. In Vineland, New "
            "Jersey, residents filed a class-action lawsuit against "
            "Microsoft, Nebius and DataOne over noise from the data "
            "center's backup generators — the city has no moratorium of "
            "its own, so a lawsuit is the tool left on the table. Google "
            "announced a $17 billion data center campus in Columbia "
            "County, Georgia the same week neighboring Augusta delayed a "
            "separate rezoning vote over air-quality concerns and Columbia "
            "County itself moved its own zoning crackdown forward. Plus: "
            "Bow, New Hampshire postpones its moratorium vote, Fairfield, "
            "Alabama faces a new lawsuit days after extending its own "
            "pause, Manitowoc County, Wisconsin residents pack a hearing, "
            "and an Orange County, Florida commissioner votes against the "
            "moratorium she proposed."
        ),
        "body": """
Welcome back to the GridWatch AI Week in Review — our Sunday roundup of the
most important data center stories from the past seven days and the context
behind each one. This week two stories
are about tools that finally arrived on schedule, one is about a company's
announcement landing in the middle of its neighbors' scrutiny, and the rest
are reminders that a pause and a lawsuit solve different problems.

---

### 1. Denton, Texas unanimously passes the 90-day moratorium its council set a deadline for back in August

**What happened:** Denton's City Council unanimously approved a 90-day
moratorium on new data center development on Dec. 2, according to
[WFAA](https://www.wfaa.com/), [NBC 5 Dallas-Fort Worth](https://www.nbcdfw.com/),
[CBS News](https://www.cbsnews.com/), [FOX 4 Dallas-Fort Worth](https://www.fox4news.com/),
[Community Impact Newspaper](https://communityimpact.com/),
[The Dallas Morning News](https://www.dallasnews.com/) and
[GovTech](https://www.govtech.com/). [Chron](https://www.chron.com/) reported
the pause was driven by water and power concerns, and NBC 5 reported the
ordinance carries "additional limitations" beyond the pause itself. This is
the same council action our own [moratorium tracker](/moratoriums.html) has
tracked since August, when members voted 4-3 to proceed toward a possible
90-day moratorium with a final-adoption date pointed at Dec. 2 — this week
is that date arriving on schedule, and with a unanimous vote instead of the
narrow one that started the process.

**Why it matters:** A lot of moratorium coverage on this blog is about
timelines slipping — council votes delayed, hearings postponed, pauses that
lapse before a replacement is ready. Denton is the opposite case: a city
government that set itself a deadline four months ago and met it.

**What to learn — a "proposed" moratorium on a tracker is a process with its
own calendar, not a maybe:** When a local government announces it's
"considering" or "moving toward" a pause, the process usually has hearing and
adoption dates attached, the way Denton's were reported back in August.
Those dates are usually public record well before the final vote. See the
[Texas state page](/states/texas.html) and our explainer on
[the hidden water cost behind these fights](/blog/hidden-water-cost).

*Sources: [WFAA](https://www.wfaa.com/);
[NBC 5 Dallas-Fort Worth](https://www.nbcdfw.com/);
[CBS News, Dec 2](https://www.cbsnews.com/);
[FOX 4 Dallas-Fort Worth, Dec 2](https://www.fox4news.com/);
[Community Impact Newspaper, Dec 2](https://communityimpact.com/);
[The Dallas Morning News, Dec 2](https://www.dallasnews.com/);
[GovTech, Dec 2](https://www.govtech.com/);
[Chron, Dec 4](https://www.chron.com/)*

---

### 2. Vineland, New Jersey residents sue Microsoft, Nebius and DataOne over data center generator noise

**What happened:** Residents near the DataOne USA data center on South
Lincoln Avenue in Vineland filed a lawsuit against Microsoft, Nebius and
DataOne this week describing noise from the site's backup generators as
"pervasive and inescapable," according to
[WHYY](https://whyy.org/), the
[New Jersey Monitor](https://newjerseymonitor.com/) and
[6abc Philadelphia](https://6abc.com/). [6abc](https://6abc.com/) reported
the suit names 62 generators at the site, and local coverage described it as
a potential class action that could cover thousands of neighboring
households. The suit was filed by the law firm Lieff Cabraser, according to
the firm's own release.

**Why it matters:** This isn't Vineland's first run-in with this project.
New Jersey's environmental regulator fined the same data center $1.07
million in September and gave it 45 days to fix the violation — not a
shutdown order, as we
[covered at the time](/blog/vineland-dataone-fine-order-2026). Vineland's
own City Council, meanwhile, has never adopted a data center moratorium or
zoning ban; it approved a $6.2 million municipal loan for the project in
December 2025. With no local pause in place and a state fine that didn't
stop the noise, a lawsuit is the tool residents have left.

**What to learn — a regulatory fine and a lawsuit aim at two different
things:** A state fine for a permit violation is about compliance with the
terms the agency already granted; it doesn't ask whether the underlying
noise is tolerable to the people living next to it, and it doesn't come with
money for anyone who was actually harmed. A private lawsuit is the tool that
can ask both those questions — but only where a community didn't already
have a moratorium or siting ordinance to prevent the conflict earlier. See
the [community page for Vineland](/communities/vineland-nj.html) and the
[moratorium tracker](/moratoriums.html).

*Sources: [WHYY](https://whyy.org/);
[New Jersey Monitor, Dec 3](https://newjerseymonitor.com/);
[6abc Philadelphia, Dec 4](https://6abc.com/)*

---

### 3. Georgia: Google announces $17 billion for Columbia County the same week Augusta delays a different company's rezoning vote

**What happened:** Google announced a $17 billion data center campus in
Columbia County, Georgia this week, according to
[Google's own announcement](https://blog.google/) and coverage from the
[Augusta Chronicle](https://www.augustachronicle.com/),
[Georgia Public Broadcasting](https://www.gpb.org/) and
[Quartz](https://qz.com/); Google's post put the project's name as the White
Oak Data Center Campus and said it would support roughly 450 jobs. The
announcement landed the same week Columbia County's own commission moved a
separate zoning ordinance tightening data center rules forward, according to
[WRDW](https://www.wrdw.com/) and the
[Augusta Chronicle](https://www.augustachronicle.com/) — a process the
county had already started in August with a proposed 180-day moratorium.
Next door in Augusta-Richmond County, commissioners delayed a rezoning vote
on a separate QTS data center project, with
[WJBF](https://www.wjbf.com/) and
[Capital B News](https://capitalbnews.org/) reporting the decision was
pushed to next month — Capital B reported that leaves it to commissioners
elected this fall. Separately, [WRDW](https://www.wrdw.com/) reported
neighbors raised air-quality concerns at a hearing on the QTS project's
proposed state air permit.

**Why it matters:** Google's White Oak campus and Augusta's QTS project are
two different companies' projects in the same metro area, going through two
different approval processes, on two different timelines. A company's own
investment announcement is also not the same thing as a zoning or permit
approval — Google's post is the company's account of its own plans, not a
record of what either county government has approved.

**What to learn — a corporate investment announcement and a local zoning
decision are different documents, made by different parties, and a week
that has both is not a contradiction:** It's easy to read "Google announces
$17 billion" and "county tightens data center zoning" as opposing signals
about one deal. They're not — one is a company describing its own plans,
the other is a local government regulating a different company's project,
and a third is that same local government regulating its own rules for
future projects. They are three separate threads, and none of them
necessarily changed because of the others. See the
[Georgia state page](/states/georgia.html), our earlier piece on
[Georgia's data center lawsuits](/blog/georgia-data-center-lawsuits-statesboro-effingham-2026),
and the community pages for
[Columbia County](/communities/columbia-county-ga.html) and
[Augusta](/communities/augusta-ga.html).

*Sources: [Google](https://blog.google/);
[Augusta Chronicle, Dec 1](https://www.augustachronicle.com/);
[Georgia Public Broadcasting, Dec 3](https://www.gpb.org/);
[Quartz](https://qz.com/);
[WRDW, Dec 3](https://www.wrdw.com/);
[WJBF, Dec 1](https://www.wjbf.com/);
[Capital B News, Dec 2](https://capitalbnews.org/)*

---

### 4. Bow, New Hampshire postpones its data center moratorium vote after a divided public hearing

**What happened:** Bow's Planning Board, which voted unanimously in
September to move toward a one-year moratorium on data center construction
after a hyperscale proposal surfaced at the former Merrimack Station coal
plant site, held a public hearing this week and postponed its final vote,
according to [New Hampshire Public Radio](https://www.nhpr.org/),
[WMUR](https://www.wmur.com/) and the
[Concord Monitor](https://www.concordmonitor.com/). NHPR and the
[New Hampshire Union Leader](https://www.unionleader.com/) both reported
residents were divided at the hearing, and
[InDepthNH.org](https://indepthnh.org/) reported the board will hold a
second hearing before deciding.

**Why it matters:** Bow has no hyperscale data center operating today — the
moratorium question is entirely about a proposal, at a single former power
plant site, that hasn't broken ground. That makes the board's caution
notable: it's taking two hearings to decide on a pause for a project that
doesn't yet exist, rather than treating a moratorium as a formality.

**What to learn — a split public hearing is itself useful information, not
just a delay:** When a board postpones a vote after hearing from a divided
room, that's the board doing what a hearing is for — finding out it doesn't
yet have consensus before making a decision that's hard to reverse. As we
covered when [four other New Hampshire towns restricted data centers despite
having none](/blog/new-hampshire-town-votes-2026), a state with no
hyperscale footprint yet can still have real fights over whether to get one.
See the [New Hampshire state page](/states/new-hampshire.html) and the
[community page for Bow](/communities/bow-nh.html).

*Sources: [New Hampshire Public Radio](https://www.nhpr.org/);
[WMUR, Dec 4](https://www.wmur.com/);
[Concord Monitor, Dec 4](https://www.concordmonitor.com/);
[New Hampshire Union Leader, Dec 4](https://www.unionleader.com/);
[InDepthNH.org, Dec 5](https://indepthnh.org/)*

---

### 5. Fairfield, Alabama: a new lawsuit over the former Walmart data center, days after the city extended its own moratorium

**What happened:** Residents sued to block a proposed data center at a
vacant Fairfield Walmart Supercenter, according to
[AL.com](https://www.al.com/), [WBRC 6 News](https://www.wbrc.com/) and
[WBHM](https://www.wbhm.org/); AL.com reported the project's cost at $150
million. Days earlier, Fairfield's City Council extended the city's
existing data center moratorium, which our tracker has carried as enacted
since last July over the same proposal, though
[Local News Matters](https://localnewsmatters.org/) described the extension
as modest and reported the council signaled openness to future development.

**Why it matters:** A moratorium and a lawsuit are not redundant here either
— Fairfield already has a pause in place, and residents are suing anyway,
which suggests the moratorium's terms don't resolve every objection to this
specific site.

**What to learn — an extension is not necessarily a continued "no":** A council that extends a pause "modestly"
while signaling openness to future development, as reported here, is not
necessarily holding the line — it may be buying time to negotiate terms
rather than planning to block the project outright. If residents are suing
over the same proposal a moratorium supposedly covers, that's a sign the
pause and the opposition aren't aimed at the same outcome. See the
[Alabama state page](/states/alabama.html), the
[community page for Fairfield](/communities/fairfield-al.html) and the
[moratorium tracker](/moratoriums.html).

*Sources: [AL.com, Dec 2](https://www.al.com/);
[WBRC 6 News, Dec 3](https://www.wbrc.com/);
[WBHM, Dec 3](https://www.wbhm.org/);
[Local News Matters, Dec 3](https://localnewsmatters.org/)*

---

### 6. Manitowoc County, Wisconsin residents pack a hearing over a draft data center ordinance

**What happened:** Manitowoc County residents filled a hearing room this
week to oppose a draft data center ordinance and push for stronger
regulations, according to the
[Herald Times Reporter](https://www.htrnews.com/),
[NBC26](https://nbc26.com/) and [WLUK](https://fox11online.com/). The county
is still working on the ordinance's terms, with coverage describing specific
community pushback on the draft language rather than a final vote.

**Why it matters:** This is a county still writing its rules before a
specific project has been approved — the fight here is over what the
ordinance will allow once it's adopted, not over a single pending
application.

**What to learn — a draft ordinance sets the baseline:** Once a county adopts a data center ordinance, the
definitions, setbacks and noise limits it contains become the baseline every
future project is measured against. Provisions are easiest to change while
the ordinance is still a draft.
See the [Wisconsin state page](/states/wisconsin.html) and the
[community page for Manitowoc County](/communities/manitowoc-county-wi.html).

*Sources: [Herald Times Reporter, Dec 1](https://www.htrnews.com/);
[NBC26, Dec 1](https://nbc26.com/);
[WLUK, Dec 1](https://fox11online.com/)*

---

### 7. Orange County, Florida passes a 12-month moratorium — and the commissioner who proposed it votes against the final version

**What happened:** Orange County commissioners voted this week to approve a
12-month moratorium on new data center applications, according to
[WESH](https://www.wesh.com/), [WFTV](https://www.wftv.com/) and
[Orlando Weekly](https://www.orlandoweekly.com/). Our tracker has carried
this proposal since September, when Vice Mayor Kelly Martinez Semrad first
asked the commission to consider a pause of at least a year because the
county's land development code has no definition for a data center at all.
[Central Florida Public Media](https://www.cfpublic.org/) reported that the
commissioner who originally proposed the moratorium ended up voting against
the version commissioners ultimately passed — the report doesn't say why.

**Why it matters:** The headline outcome — a moratorium passed — is simple.
What happened inside the vote is not: a sponsor voting against her own
proposal usually means the final ordinance changed enough between proposal
and passage that it no longer did what she wanted, but neither outlet we
read explains what changed.

**What to learn — "the moratorium passed" doesn't tell you whether it passed
in the form its original sponsor wanted:** A proposal and the ordinance that
eventually clears a vote can diverge significantly through amendments,
negotiation and compromise. When a sponsor votes no on the final form of
their own proposal, the vote count alone doesn't show what changed. See the
[Florida state page](/states/florida.html) and the
[community page for Orange County](/communities/orange-county-fl.html).

*Sources: [WESH, Dec 2](https://www.wesh.com/);
[WFTV, Dec 1](https://www.wftv.com/);
[Orlando Weekly, Dec 2](https://www.orlandoweekly.com/);
[Central Florida Public Media, Dec 2](https://www.cfpublic.org/)*

---

### What to watch next week

- **Denton, TX** — what, if anything, the city puts in place before the
  90-day moratorium expires in early March
- **Vineland, NJ** — whether Microsoft, Nebius or DataOne respond publicly
  to the generator-noise suit, and whether City Council takes up a
  moratorium or zoning ordinance of its own
- **Columbia County, GA** — whether the zoning ordinance tightening data
  center rules reaches a final commission vote
- **Augusta, GA** — the rescheduled rezoning vote on the QTS project, and
  whether newly elected commissioners handle it differently
- **Bow, NH** — the outcome of the Planning Board's second hearing on the
  one-year moratorium
- **Fairfield, AL** — how the lawsuit over the former Walmart site proceeds
  alongside the city's "modest" moratorium extension
- **Manitowoc County, WI** — whether the draft ordinance changes in
  response to this week's hearing before it comes up for a vote

---

*Every Sunday we cover the week's most important data center stories
and explain the underlying concepts. Know
a story we should cover? Reach out at hello@aigridwatch.com or sign up for
the newsletter below.*
""",
    },
]
