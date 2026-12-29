# Daily run playbook (for the scheduled Claude task)
1. Read CONTINUITY.md, STORY_BIBLE.md, state/status.md, experiments.md.
2. Pull YouTube analytics (Windsor get_data / vidIQ video_performance) for all episodes; note views, retention, subscribers; append a row to experiments.md.
3. Write episode N: script (new event + new location/action, cliffhanger, English), voice via kokoro (needs model files; see factory/), changes_epN.json with a cause for every light/object change, render with factory/engine.html (three.js + SwiftShader), audio mix, encode (<=100 MB, crf 24).
4. Check: contact-sheet stills, brightness-jump lint, CONTINUITY rules. Fix before publishing.
5. Commit episodes/epNN.mp4, push, then Windsor youtube_upload_video with the raw URL, made_for_kids=false, AI disclosure on, publish_at scheduled.
6. Update state/status.md, send morning report.
