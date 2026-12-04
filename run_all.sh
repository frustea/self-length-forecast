#!/bin/zsh
# Full run: 120 questions, 1 forecast + 2 answers each. Gemini and Claude in parallel; Devin two models at a time (rate limit).
cd "$(dirname "$0")"
for m in gemini-3-flash gemini-3.1-pro gemini-3.5-flash gemini-3.8-flash gemini-4-hydrogen gemini-4-neon gemini-4-carbon; do
  python3 run.py $m --reps 2 --threads 4 > logs/full_$m.log 2>&1 &
done
for m in claude-haiku-5.5 claude-sonnet-5.5 claude-opus-5.5 claude-fable-5.2; do
  python3 run.py $m --reps 2 --threads 4 > logs/full_$m.log 2>&1 &
done
( for m in gpt-6.2-astra gpt-6.2-sol gpt-6.1-sol gpt-6-sol; do python3 run.py $m --reps 2 --threads 3 > logs/full_$m.log 2>&1; done ) &
( for m in grok-4.7 grok-4.6 gpt-5.6-sol; do python3 run.py $m --reps 2 --threads 3 > logs/full_$m.log 2>&1; done ) &
wait
cat logs/full_*.log
