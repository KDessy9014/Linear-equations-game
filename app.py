from flask import Flask, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<style>
body{
    margin:0;
    font-family:Segoe UI,sans-serif;
    background:#111;
    color:white;
    overflow:hidden;
    height:100vh;
    position:relative;
}
.player-area{
    height:50vh;
    display:flex;
    flex-direction:column;
    align-items:center;
    justify-content:center;
    padding:8px;
}
#p2{
    transform:rotate(180deg);
    background:#2c3e50;
}
#p1{
    background:#34495e;
}
.question-center{
    position:absolute;
    top:50%;
    left:50%;
    transform:translate(-50%,-50%);
    width:90%;
    max-width:340px;
    height:140px;
    display:flex;
    flex-direction:column;
    justify-content:space-between;
    z-index:20;
}
.question-top,.question-bottom{
    padding:15px;
    border-radius:12px;
    text-align:center;
    font-size:1rem;
    font-weight:bold;
    color:white;
}
.question-top{
    transform:rotate(180deg);
}
.easy-bg{
    background:linear-gradient(135deg,#16a085,#2ecc71);
}
.medium-bg{
    background:linear-gradient(135deg,#f39c12,#e67e22);
}
.hard-bg{
    background:linear-gradient(135deg,#8e44ad,#e74c3c);
}
.entry{
    background:white;
    color:black;
    width:180px;
    height:40px;
    font-size:1.1rem;
    text-align:center;
    border-radius:6px;
    line-height:40px;
    margin-bottom:6px;
}
.dial-pad{
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:5px;
    width:95%;
    max-width:320px;
}
button{
    padding:10px;
    font-size:0.9rem;
    border:none;
    border-radius:8px;
    font-weight:bold;
}
.submit{
    grid-column:span 4;
    background:#27ae60;
    color:white;
}
.score{
    color:#f1c40f;
    margin-bottom:5px;
    font-weight:bold;
}
#nameScreen,#rulesScreen{
    position:fixed;
    top:0;
    left:0;
    width:100%;
    height:100%;
    background:rgba(0,0,0,0.96);
    display:flex;
    flex-direction:column;
    justify-content:center;
    align-items:center;
    z-index:100;
}
#rulesScreen{
    display:none;
}
input{
    padding:10px;
    width:220px;
    border:none;
    border-radius:6px;
    text-align:center;
}
.diff-row{
    display:flex;
    gap:10px;
}
.easy{background:#2ecc71;color:white;}
.medium{background:#f39c12;color:white;}
.hard{background:#e74c3c;color:white;}
</style>
</head>

<body>

<audio id="correctSound" src="/static/correct.mp3"></audio>
<audio id="wrongSound" src="/static/wrong.mp3"></audio>
<audio id="clickSound" src="/static/click.mp3"></audio>

<div id="nameScreen">
    <h2>Enter Player Names</h2>

    <input id="p1name" placeholder="Player 1"><br><br>
    <input id="p2name" placeholder="Player 2"><br><br>

    <h3>Number of Questions</h3>
    <input id="totalQuestions" type="number" value="50"><br><br>

    <h3>Select Difficulty</h3>

    <div class="diff-row">
        <button class="easy" onclick="setDiff('easy')">Easy</button>
        <button class="medium" onclick="setDiff('medium')">Medium</button>
        <button class="hard" onclick="setDiff('hard')">Hard</button>
    </div>

    <p id="diffText">Selected: EASY</p>
    <button onclick="showRules()" class="easy">START</button>
</div>

<div id="rulesScreen">
    <h2>Game Rules</h2>
    <ul>
        <li>Easy = 1 mark</li>
        <li>Medium = 2 marks</li>
        <li>Hard = 3 marks</li>
        <li>Decimal and Fraction answers allowed</li>
    </ul>

    <button onclick="startGame()" class="easy">PLAY</button>
</div>

<div id="p2" class="player-area">
    <div class="score" id="s2">P2: 0</div>
    <div id="d2" class="entry"></div>
    <div class="dial-pad" id="pad2"></div>
</div>

<div class="question-center">
    <div class="question-top" id="qTop"></div>
    <div class="question-bottom" id="qBottom"></div>
</div>

<div id="p1" class="player-area">
    <div id="d1" class="entry"></div>
    <div class="score" id="s1">P1: 0</div>
    <div class="dial-pad" id="pad1"></div>
</div>

<script>

let ans = 0;
let round = 1;
let scores = {1:0,2:0};
let input = {1:"",2:""};
let diff = "easy";
let marks = 1;
let total = 50;

let player1 = "Player 1";
let player2 = "Player 2";

const qTop = document.getElementById("qTop");
const qBottom = document.getElementById("qBottom");
const s1 = document.getElementById("s1");
const s2 = document.getElementById("s2");

function playCorrect(){
    let sound = document.getElementById("correctSound");
    sound.currentTime = 0;
    sound.play();
}

function playWrong(){
    let sound = document.getElementById("wrongSound");
    sound.currentTime = 0;
    sound.play();
}

function playClick(){
    let sound = document.getElementById("clickSound");
    sound.currentTime = 0;
    sound.play();
}

function buildPad(player){
    let pad = document.getElementById("pad"+player);
    let nums = ["1","2","3","4","5","6","7","8","9","0",".","-","/"];

    nums.forEach(n=>{
        pad.innerHTML += `<button onclick="add(${player},'${n}')">${n}</button>`;
    });

    pad.innerHTML += `<button onclick="clearN(${player})">CLR</button>`;
    pad.innerHTML += `<button class="submit" onclick="check(${player})">SUBMIT</button>`;
}

buildPad(1);
buildPad(2);

function gcd(a,b){
    a = Math.abs(a);
    b = Math.abs(b);
    while(b){
        let t = b;
        b = a % b;
        a = t;
    }
    return a;
}

function toFraction(num){
    if(Number.isInteger(num)){
        return num.toString();
    }

    let denominator = 1000;
    let numerator = Math.round(num * denominator);

    let factor = gcd(numerator, denominator);

    numerator /= factor;
    denominator /= factor;

    return numerator + "/" + denominator;
}

function parseAnswer(value){

    if(value.includes("/")){
        let parts = value.split("/");

        if(parts.length !== 2){
            return NaN;
        }

        let numerator = parseFloat(parts[0]);
        let denominator = parseFloat(parts[1]);

        if(denominator === 0){
            return NaN;
        }

        return numerator / denominator;
    }

    return parseFloat(value);
}

function setDiff(d){
    diff = d;
    document.getElementById("diffText").innerText =
        "Selected: " + d.toUpperCase();
}

function showRules(){
    player1 = document.getElementById("p1name").value || "Player 1";
    player2 = document.getElementById("p2name").value || "Player 2";
    total = parseInt(document.getElementById("totalQuestions").value) || 50;

    document.getElementById("nameScreen").style.display = "none";
    document.getElementById("rulesScreen").style.display = "flex";
}

function startGame(){
    document.getElementById("rulesScreen").style.display = "none";
    update();
    nextQ();
}

function update(){
    s1.innerText = player1 + ": " + scores[1];
    s2.innerText = player2 + ": " + scores[2];
}

function nextQ(){

    if(round > total){
        end();
        return;
    }

    let x, a;
    let questionText = "";

    if(diff === "easy"){
        x = Math.floor(Math.random()*41)-20;
        if(x===0) x=5;

        a = Math.floor(Math.random()*10)+2;
        questionText = a + "x = " + (a*x);

        ans = x;
        marks = 1;
    }

    else if(diff === "medium"){
        x = Math.floor(Math.random()*31)-15;
        if(x===0) x=4;

        const styles = [
            ()=>"2x + x = " + (3*x),
            ()=>"3x - 4 = " + ((3*x)-4),
            ()=>"2(x+3) = " + (2*(x+3)),
            ()=>"x/2 + x/3 = " + toFraction((x/2)+(x/3)),
            ()=>"4x + 2x = " + (6*x),
            ()=>"3x/2 = " + toFraction((3*x)/2),
            ()=>"5 + x - 2 = " + (x+3),
            ()=>"x/4 + 3 = " + toFraction((x/4)+3),
            ()=>"2x + x/2 = " + toFraction((2*x)+(x/2)),
            ()=>"(x+4)/2 = " + toFraction((x+4)/2)
        ];

        questionText = styles[Math.floor(Math.random()*10)]();

        ans = x;
        marks = 2;
    }

    else{
        let numerator = Math.floor(Math.random()*41)-20;
        let denominator = Math.floor(Math.random()*5)+2;

        if(numerator===0){
            numerator = -7;
        }

        x = numerator / denominator;

        const styles = [
            ()=>"x/2 + x/3 - x/6 = " + toFraction((x/2)+(x/3)-(x/6)),
            ()=>"3(x+2) - 2x = " + toFraction(3*(x+2)-2*x),
            ()=>"(2x+3)/4 = " + toFraction((2*x+3)/4),
            ()=>"5x/2 - x/3 = " + toFraction((5*x/2)-(x/3)),
            ()=>"2(x+3) + 3(x-2) = " + toFraction(2*(x+3)+3*(x-2)),
            ()=>"(x/2) + (x/4) + 5 = " + toFraction((x/2)+(x/4)+5),
            ()=>"4x - x/2 + 3 = " + toFraction((4*x)-(x/2)+3),
            ()=>"(3x+6)/3 = " + toFraction((3*x+6)/3),
            ()=>"x/5 + x/2 = " + toFraction((x/5)+(x/2)),
            ()=>"2(x+4) - (x/2) = " + toFraction((2*(x+4))-(x/2))
        ];

        questionText = styles[Math.floor(Math.random()*10)]();

        ans = x;
        marks = 3;
    }

    qTop.className = "question-top";
    qBottom.className = "question-bottom";

    if(diff==="easy"){
        qTop.classList.add("easy-bg");
        qBottom.classList.add("easy-bg");
    }
    else if(diff==="medium"){
        qTop.classList.add("medium-bg");
        qBottom.classList.add("medium-bg");
    }
    else{
        qTop.classList.add("hard-bg");
        qBottom.classList.add("hard-bg");
    }

    let fullQuestion = "Q " + round + " of " + total + ": " + questionText;

    qTop.innerText = fullQuestion;
    qBottom.innerText = fullQuestion;

    round++;
}

function add(player,value){

    playClick();

    if(value === "-" && input[player].length > 0){
        return;
    }

    if(value === "." && input[player].includes(".")){
        return;
    }

    if(value === "/"){
        if(input[player].includes("/") || input[player]==="" || input[player]==="-"){
            return;
        }
    }

    input[player] += value;
    document.getElementById("d"+player).innerText = input[player];
}

function clearN(player){
    input[player] = "";
    document.getElementById("d"+player).innerText = "";
}

function freeze(player){
    let pad = document.getElementById("pad"+player);

    pad.querySelectorAll("button").forEach(btn=>btn.disabled=true);

    setTimeout(()=>{
        pad.querySelectorAll("button").forEach(btn=>btn.disabled=false);
    },1500);
}

function check(player){

    let userAnswer = parseAnswer(input[player]);

    if(Math.abs(userAnswer - ans) < 0.001){
        playCorrect();
        scores[player] += marks;
        update();
        clearN(player);
        nextQ();
    }
    else{
        playWrong();
        freeze(player);
        clearN(player);
    }
}

function end(){

    let winner = "Draw!";

    if(scores[1] > scores[2]){
        winner = player1 + " Wins!";
    }
    else if(scores[2] > scores[1]){
        winner = player2 + " Wins!";
    }

    alert(
        "Game Over!\\n\\n" +
        player1 + ": " + scores[1] + "\\n" +
        player2 + ": " + scores[2] + "\\n\\n" +
        winner
    );
}

</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)