#!/bin/bash
# Batch-fetch remaining 100-superskills SKILL.md files, priority order.
# Stops immediately on 429. Usage: run_batches.sh
cd ~/workspace/living-pen-build/deep/100-superskills || exit 1
BATCHES=(
"motion-director-pro video-editing-captions video-prompt-director reels-shorts-factory music-song-brief voiceover-tts-direction ui-motion-microinteractions svg-illustration-icons"
"ideation-100-ideas prompt-architect-reasoning-models prompt-master-pro system-prompt-architect llm-judge-eval-lab llm-judge-evals red-team-premortem strategy-decision-sensitivity"
"python-pro typescript-node-pro testing-suite-complete legacy-code-migration performance-optimization software-architecture-adr structured-output-json rag-knowledge-base"
"sql-data-analysis notebooks-python-analysis mobile-app-builder website-design-system web-scraping-automation security-audit-stride research-deep-citations prompt-injection-defense"
"kosif-mimic storytelling-scripts image-critique-reverse-prompt image-prompt-forge photo-lighting-plan product-photo-mockups pixel-art-game-assets pixel-studio-painter"
"podcast-production youtube-channel-strategy thumbnail-social-graphics translation-localization-ar language-coach-arabic-english kosif-social kosif-one landing-page-premium"
"market-competitor-research math-science-tutor newsletter-email-marketing office-prompts-library pdf-forms-reports pitch-deck-investor powerpoint-decks seo-content-architecture"
"technical-docs-readme word-documents-pro invoices-quotes-contracts"
)
for batch in "${BATCHES[@]}"; do
  for skill in $batch; do
    python3 fetch_skill.py "$skill"
    rc=$?
    if [ $rc -eq 2 ]; then echo "STOPPING ON 429 at $skill"; exit 2; fi
    sleep 2
  done
  echo "--- batch done ---"
done
echo "ALL BATCHES DONE"
ls sources/ | wc -l
