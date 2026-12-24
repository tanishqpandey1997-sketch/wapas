#!/bin/bash
# joins the rendered parts with the sound
cd "$(dirname "$0")"; S=setpts=PTS-STARTPTS
FC="[0:v]split=2[a0][a1];[2:v]split=2[b0][b1];[a0]trim=end_frame=165,$S[1];[1:v]trim=end_frame=24,$S[2];[4:v]$S[3];[a1]trim=start_frame=336,$S[4];[b0]trim=end_frame=261,$S[5];[5:v]$S[6];[b1]trim=start_frame=360:end_frame=369,$S[7];[3:v]$S[8];[1][2][3][4][5][6][7][8]concat=n=8:v=1,split[k][m];[m]scale=1920:1080:flags=lanczos[h]"
ffmpeg -y -v error -i seg/A.mp4 -i seg/X.mp4 -i seg/B.mp4 -i seg/Y.mp4 -i seg/P1.mp4 -i seg/P2.mp4 -i sound.wav -filter_complex "$FC" -map "[k]" -map 6:a -c:v h264_videotoolbox -b:v 45M -profile:v high -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -movflags +faststart "Wapas film 4K.mp4" -map "[h]" -map 6:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -movflags +faststart "Wapas film.mp4"
