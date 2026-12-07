# Evaluation log — <device>

HADK process map template (`docs/process-map.md` in the core). Subjective validation — listening, playing, the feel in the hands, blind
A/B — is recorded as strictly as a measurement: the **owner's verdict verbatim** and the **version of the build
evaluated** (otherwise a month later nobody can tell what the conclusion was about). A D/T method of a requirement
may cite a record (`EV-NNN`). New records on top. Keep the `<!-- hadk:… -->` comments: tools read the tables by them (headings and column names may be reworded).

<!-- hadk:table=eval.log -->
| EV-ID <!-- hadk:col=ev.id --> | Date <!-- hadk:col=ev.date --> | Build (version, configuration) <!-- hadk:col=ev.build --> | What was evaluated and how (scenario, A/B, duration) <!-- hadk:col=ev.what --> | Owner's verdict (verbatim) <!-- hadk:col=ev.verdict --> | Conclusion and action (HYP, REQ, decision) <!-- hadk:col=ev.outcome --> |
|---|---|---|---|---|---|
