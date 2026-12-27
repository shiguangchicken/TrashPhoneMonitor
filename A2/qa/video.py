"""Decode only explicitly supplied virtual camera MP4s and summarize (no video retained here)."""
import csv, json, subprocess, sys
assert len(sys.argv)>1, 'supply MP4 files as arguments'
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['segment','codec','width','height','rotation','duration_s','frames','max_pts_gap_s','bytes','decode'])
for i,f in enumerate(sys.argv[1:],1):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_packets','-show_format','-of','json',f]))
    stream,=meta['streams']
    assert stream['codec_name']=='h264' and int(stream['nb_frames'])==len(meta['packets'])
    for key in ('dts_time','pts_time'):
        t=[float(pkt[key]) for pkt in meta['packets']]
        dt=[b-a for a,b in zip(t,t[1:])]
        assert min(dt)>0
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',f,'-fps_mode','passthrough','-enc_time_base','-1','-f','null','-'],check=True)
    writer.writerow([i,stream['codec_name'],stream['width'],stream['height'],stream.get('side_data_list',[{}])[0].get('rotation',0),
                     stream['duration'],len(t),round(max(dt),6),meta['format']['size'],'OK'])
