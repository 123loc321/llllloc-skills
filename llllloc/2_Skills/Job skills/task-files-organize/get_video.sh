#!/bin/zsh
# get_video.sh: download web videos at the highest resolution, ready for Premiere.
# Usage: get_video.sh "<link>" "<out folder>" "<name prefix>"
# 1. yt-dlp takes the biggest picture there is, any codec (H.264 only wins a tie).
# 2. Any file Premiere or the Mac preview cannot read (VP9, AV1, Opus...) is converted
#    to H.264 + AAC .mp4, constant frame rate, crf 14. The web original goes to
#    <out folder>/_DELETE/<YYMMDD>_web codec originals/.
# Prints one line per final file: OK <file> <codec> <WxH> <fps>.
# Needs: yt-dlp, ffmpeg, ffprobe (Homebrew). Photos in a post are not downloaded.
url="$1"; out="$2"; pre="$3"
[[ -z "$url" || -z "$out" || -z "$pre" ]] && { echo "usage: get_video.sh <link> <out folder> <prefix>"; exit 2; }
mkdir -p "$out"
files=("${(@f)$(yt-dlp --no-progress --no-warnings -q \
  -f "bv*+ba/b" -S "res,fps,vcodec:h264,acodec:aac" --merge-output-format mp4 \
  -o "$out/${pre}_%(id)s_%(autonumber)02d.%(ext)s" --print after_move:filepath "$url")}")
[[ -z "${files[1]}" ]] && { echo "FAIL no video: $url"; exit 1; }
for f in $files; do
  [[ -f "$f" ]] || { echo "FAIL missing $f"; continue; }
  v=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$f")
  a=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$f")
  rate=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$f")
  case "$rate" in 24000/1001|2997/125) r=24000/1001;; 30000/1001) r=30000/1001;; 60000/1001) r=60000/1001;;
    24/1) r=24;; 25/1) r=25;; 30/1) r=30;; 50/1) r=50;; 60/1) r=60;;
    *) r=$(python3 -I -c "x=eval('$rate');print(min([24,25,30,50,60],key=lambda s:abs(s-x)))");; esac
  vok=0; [[ "$v" == (h264|hevc|prores) ]] && vok=1
  aok=0; [[ -z "$a" || "$a" == (aac|mp3|pcm_*) ]] && aok=1
  if (( !vok || !aok )); then
    tmp="${f:h}/_conv_${f:t:r}.mp4"
    if (( vok )); then vargs=(-c:v copy); else
      vargs=(-c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -profile:v high -r $r -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2"); fi
    ffmpeg -v error -y -i "$f" -map 0:v:0 -map '0:a:0?' $vargs -c:a aac -b:a 256k -movflags +faststart "$tmp" \
      || { echo "FAIL convert $f"; rm -f "$tmp"; continue; }
    old="$out/_DELETE/$(date +%y%m%d)_web codec originals"; mkdir -p "$old"
    mv "$f" "$old/${f:t}"; f="${f:r}.mp4"; mv "$tmp" "$f"
  fi
  echo "OK ${f:t} $(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate -of default=nw=1:nk=1 "$f" | tr '\n' ' ')"
done
