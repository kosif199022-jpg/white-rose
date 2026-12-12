from sources import verify_media, temporal_review, delivery_check
import json
p='StarParcel-V6.mp4'
result=verify_media.verify_video(p,expected_fps=24,width=1920,height=1080,expected_frames=528,expected_audio=True)
t=temporal_review.analyze(p,planned_cuts=(48,96,132,204,240,312,432),chroma=True)
d=delivery_check.delivery_check_plan(p,{'duration_s':22,'fps':24,'av_edge_tolerance_s':.05,'width':1920,'height':1080,'loudness_lufs':-16.0})
json.dump({'red':result,'temporal':t,'delivery':d},open('studio-qa.json','w'),indent=2,ensure_ascii=False)
