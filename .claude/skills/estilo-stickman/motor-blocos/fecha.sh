#!/bin/bash
# junta imagem + som
cd ~/projetos/casa-abandonada && ffmpeg -y -v error -i imagem.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest final.mp4 && ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,r_frame_rate -of csv final.mp4
