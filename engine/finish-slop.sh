set -euo pipefail
timed() { local phase=$1; shift; python timing.py run "$phase" -- "$@"; }
timed finish.mux ffmpeg -v error -y -i slop-silent.mp4 -i slop-master.wav -map 0:v -map 1:a -c:v copy -af volume=-0.65dB,aresample=48000 -c:a aac -b:a 192k -metadata title="SlopNews" -movflags +faststart SlopNews-Master.mp4
timed finish.probe ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,sample_rate -of compact SlopNews-Master.mp4
timed finish.contact-sheet ffmpeg -v error -xerror -threads 2 -i SlopNews-Master.mp4 -vf "fps=1/5,scale=140:249,tile=8x5" -frames:v 1 -y SlopNews-Check.jpg
timed finish.loudness ffmpeg -hide_banner -i SlopNews-Master.mp4 -vn -af ebur128=peak=true -f null - 2>&1|tail -14
timed finish.copy-captions cp SlopNews.srt SlopNews-Master.srt
timed finish.delivery-encode python delivery.py SlopNews-Master.mp4 SlopNews.mp4
