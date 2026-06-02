I'll research current AI tools across each production stage: schematic and layout, autorouting, firmware, artwork, sourcing, and fab checks. Starting now.Synthesized AI-EDA tools across production pipeline stagesSynthesized AI-EDA tools across production pipeline stagesHere is the AI tooling mapped to each production stage, then the stack I recommend for your 4-medal KiCad run.
Schematic and part selection

Flux Copilot: browser EDA with conversational schematic generation, live BOM tracking, and AI routing. Flux Copilot takes chat prompts and turns them into a schematic, keeps track of the bill of materials as the design progresses, and closes the cycle with AI PCB routing. The Spring 2026 update added improved AI auto-layout that needs less cleanup plus sourcing-aware design with real-time pricing and availability. Strong for a greenfield start, but lives outside KiCad. All About CircuitsFlux
SnapMagic Copilot: natural-language schematic help with supply data. Trained on datasheets, it handles repetitive tasks like adding bypass capacitors, automates schematics from scratch, and optimizes a BOM by cost or power with real-time supply chain data. Snapmagic
ALT TAB Circuit Copilot: free KiCad plugin. Describe your circuit in plain English and the agent selects components, defines nets, and drafts the schematic directly in KiCad, plus batch-modifies footprints or swaps components across the project with one command. Alttab

Board layout and routing

Quilter: autonomous layout. Founded by a former SpaceX engineer, Quilter automates placement, routing, and verification through physics-driven reinforcement learning to deliver completed designs in minutes. You upload native Altium, Cadence, Siemens, or KiCad projects, set constraints, and download in the same native format to run DRC and export fab files in the CAD you already use. A free tier gives access with unlimited iterations. Built for dense and high-speed boards, so overkill for a 2-layer medal, but free to test. Business Wire + 2

Medal artwork

I generate clean SVG line art here (paddle, ball, KdG text, rank). Vector-direct beats AI raster art, which needs tracing and loses fine detail.
KiCad imports SVG graphics straight into the PCB editor via File, Import, Graphics. svg2shenzhen is a fork tailored for making PCB art, supporting drill, edge cut, copper, silkscreen, and mask layers from Inkscape SVG. HackadayGitHub

Firmware

Claude Code writes, compiles, and flashes the tinyAVR animation code on your machine. You already run Claude Code.
kicad-happy: a Claude Code plugin for KiCad. It analyzes schematics, PCB layouts, and Gerbers with 44 EMC rule checks, runs SPICE when ngspice is available, downloads datasheets, sources components, and preps boards for fabrication, working with Claude Code as a plugin or a GitHub Action. GitHub

Component CAD models

SnapMagic Search (formerly SnapEDA): free symbols, footprints, and 3D models used by over 1.5 million designers, compatible with KiCad and other major tools. An AI Model Generator and InstaBuild create parts that are missing. Use for the ATtiny, RGB LEDs, slide switch, and CR2032 holder. DigiKeySnapEDA

Manufacturing checks

JLCPCB JLCDFM: free pre-order gate. It runs on your Gerbers and flags issues a generic CAD DRC misses, like acid traps in acute-angle junctions, copper slivers too narrow to etch, and drill hits too close to the board edge. After you upload BOM and pick-and-place files, it auto-matches your bill of materials against the JLCPCB assembly parts library. Run after KiCad DRC, before ordering. JLCPCBJlcdfm

Drive KiCad directly from Claude

KiCAD MCP Server (mixelpixx): an MCP server that lets Claude place components, create custom symbols and footprints, route connections, run checks, and export production files by talking to your AI assistant. It works through the pcbnew Python API and needs KiCad 9 with the Python module installed. GitHubLobeHub

Recommended stack for 4 medals:

Core: Claude Code plus the kicad-happy plugin and the KiCAD MCP server. No new subscriptions, fits your setup, covers schematic edits, review, firmware, and fab prep.
In-editor helper: ALT TAB Circuit Copilot, free.
Footprints: SnapMagic Search, free.
Artwork: SVG from me, imported via svg2shenzhen.
Pre-order gate: JLCDFM plus the JLCPCB Gerber viewer and instant quote.
Skip Quilter and Flux for this board. A chip, a few LEDs, and a switch route by hand in under an hour. Test Quilter free only out of curiosity.

Teaching bonus: the same stack doubles as a lecture on AI in EDA for your IoT cohort. Students see schematic copilots, autonomous routing, and AI design review on a real board they wear.
Want me to start the SVG medal face, or write the Claude Code kickoff that wires in kicad-happy and the MCP server?