// Clock
setInterval(()=>{
    document.getElementById('clock').innerText=new Date().toLocaleTimeString('zh-TW',{hour12:false});
},1000);

let alarms=[];
const API='/api/alarms';

// --- Sensor Logic ---

// 1. HTTP Polling
async function pollSensors(){
    try{
        const r=await fetch('/api/sensors');
        const d=await r.json();
        document.getElementById('http-temp').innerText=d.temp;
        document.getElementById('http-humi').innerText=d.humi;
        document.getElementById('http-light').innerText=d.light;
    }catch(e){}
}
setInterval(pollSensors, 5000); // Poll every 5s

let mqttClient;
let deviceMac = "";

async function initMQTT(){
    const client = new Paho.MQTT.Client("broker.emqx.io", 8083, "web_" + parseInt(Math.random()*10000));
    client.onConnectionLost = (o)=>{console.log("MQTT Lost:"+o.errorMessage); setTimeout(initMQTT, 5000);};
    client.onMessageArrived = (m)=>{
        document.getElementById('mqtt-topic').innerText = m.destinationName;
        const d = JSON.parse(m.payloadString);
        document.getElementById('mqtt-temp').innerText=d.temp;
        document.getElementById('mqtt-humi').innerText=d.humi;
        document.getElementById('mqtt-light').innerText=d.light;
    };
    client.connect({
        onSuccess:()=>{
            console.log("MQTT Connected");
            fetch('/api/sensors').then(r=>r.json()).then(d=>{
                if(d.topic){
                    client.subscribe(d.topic);
                    document.getElementById('mqtt-topic').innerText = d.topic;
                }
            });
        },
        useSSL: false
    });
}
setTimeout(initMQTT, 1000);

// --- Alarm Logic ---
async function load(){
    const r=await fetch(API);
    alarms=await r.json();
    const l=document.getElementById('list');
    l.innerHTML='';
    alarms.forEach((a,i)=>{
        const ds=Object.entries(a.days).filter(x=>x[1]).map(x=>x[0]).join(' ')||'一次性';
        l.innerHTML+=`<div class="card"><label class="switch"><input type="checkbox" ${a.enable?'checked':''} onchange="tog(${i},this.checked)"><span class="slider"></span></label><div><span class="time-disp">${a.time}</span><span class="days-disp">${ds}</span></div><button class="btn-del" onclick="del(${i})">🗑️</button></div>`;
    });
}
async function tog(i,v){alarms[i].enable=v;await fetch(API,{method:'PUT',body:JSON.stringify({index:i,alarm:alarms[i]})});}
async function del(i){if(confirm('刪除?')){await fetch(API,{method:'DELETE',body:JSON.stringify({index:i})});load();}}
function openM(){document.getElementById('modal').style.display='block';document.getElementById('idx').value='';document.getElementById('t').value='07:00';document.querySelectorAll('.ds input').forEach(x=>x.checked=false);}
function closeM(){document.getElementById('modal').style.display='none';}
async function save(){
    const t=document.getElementById('t').value;
    const ds={Sun:g('d0'),Mon:g('d1'),Tue:g('d2'),Wed:g('d3'),Thu:g('d4'),Fri:g('d5'),Sat:g('d6')};
    await fetch(API,{method:'POST',body:JSON.stringify({time:t,enable:true,days:ds})});
    closeM();load();
}
function g(id){return document.getElementById(id).checked;}

load();