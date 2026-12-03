#!/bin/bash
# wifi.sh check   : signal, link, 2 speed tests, this Mac's own traffic, Vietnam vs Singapore download
# wifi.sh rejoin  : Wi-Fi off 4 s, on, wait until the internet answers (max 30 s)
# Read-only except "rejoin". Nothing runs in parallel, so no test spoils another.
IF=$(networksetup -listallhardwareports | awk '/Wi-Fi/{getline; print $2}'); IF=${IF:-en0}

link(){ system_profiler SPAirPortDataType -json 2>/dev/null | python3 -c "
import json,sys
for i in json.load(sys.stdin)['SPAirPortDataType'][0]['spairport_airport_interfaces']:
  c=i.get('spairport_current_network_information')
  if c and c.get('spairport_network_channel'): print('link: channel', c.get('spairport_network_channel'), '| signal/noise', c.get('spairport_signal_noise'), '| rate', c.get('spairport_network_rate'), 'Mbps')"; }

speed(){ networkQuality -s -c -M 20 2>/dev/null | python3 -c "
import json,sys
d=json.load(sys.stdin); print('speed $1: down', round(d['dl_throughput']/1e6,1), 'Mbps | up', round(d['ul_throughput']/1e6,1), 'Mbps | idle delay', round(d.get('base_rtt',0)), 'ms')" || echo "speed $1: test failed"; }

dl(){ curl -s -o /dev/null -w "$1: %{speed_download}\n" --max-time 12 "$2" | awk -F': ' '{printf "%s: %.1f Mbps\n", $1, $2*8/1e6}'; }

case "$1" in
  check)
    link
    speed 1; speed 2
    a=$(netstat -ib -I "$IF" | awk 'NR==2{print $7+$10}'); sleep 10; b=$(netstat -ib -I "$IF" | awk 'NR==2{print $7+$10}')
    echo "this Mac's own traffic: $(( (b-a)/10/1024 )) KB/s"
    ping -c 30 -i 0.2 -q 1.1.1.1 | tail -1 | sed 's/^/internet ping: /'
    dl "download Vietnam (bizfly)" "https://mirror.bizflycloud.vn/ubuntu/ls-lR.gz"
    dl "download Singapore (cloudflare)" "https://speed.cloudflare.com/__down?bytes=50000000" ;;
  rejoin)
    networksetup -setairportpower "$IF" off; sleep 4; networksetup -setairportpower "$IF" on
    for i in $(seq 1 30); do ping -c1 -t2 1.1.1.1 >/dev/null 2>&1 && { echo "back online after ${i} s"; exit 0; }; sleep 1; done
    echo "NOT back online after 30 s"; exit 1 ;;
  *) echo "usage: wifi.sh check | rejoin"; exit 2 ;;
esac
