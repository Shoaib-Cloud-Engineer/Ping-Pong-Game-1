from flask import Flask, render_template_string, request

app = Flask(__name__)

# Home Page: One username
home_html = """
<!DOCTYPE html>
<html>
<head>
  <title>THE PING PONG STUDIO</title>
  <style>
    body { background: black; color: white; font-family: Arial, sans-serif; text-align: center; }
    input { padding: 10px; font-size: 16px; margin-top: 10px; }
    button { padding: 10px 20px; font-size: 16px; background: purple; color: white; border: none; cursor: pointer; margin-top: 10px; }
    h1 { color: violet; }
  </style>
</head>
<body>
  <h1>🎮 THE PING PONG STUDIO 🎮</h1>
  <form method="POST" action="/start">
    <p>Enter Your Username:</p>
    <input type="text" name="player" required>
    <br><br>
    <button type="submit">Start Game</button>
  </form>
</body>
</html>
"""

# Game Page
game_html = """
<!DOCTYPE html>
<html>
<head>
  <title>Pong Game</title>
  <style>
    body { background: black; color: white; text-align: center; font-family: Arial, sans-serif; }
    h2 { color: violet; }
    canvas { background: #111; display: block; margin: auto; border: 2px solid violet; }
  </style>
</head>
<body>
  <h2>🎮 {{player}} vs AI | THE PING PONG STUDIO 🎮</h2>
  <canvas id="pong" width="800" height="400"></canvas>

  <script>
    const canvas = document.getElementById("pong");
    const ctx = canvas.getContext("2d");

    const paddleWidth = 10, paddleHeight = 100;
    const ballRadius = 10;

    // Player & AI
    let player = { x: 0, y: canvas.height/2 - paddleHeight/2, dy: 0, score: 0 };
    let ai = { x: canvas.width - paddleWidth, y: canvas.height/2 - paddleHeight/2, score: 0 };

    // Ball
    let ball = { x: canvas.width/2, y: canvas.height/2, dx: 7, dy: 7, speed: 7 };
    let hitCount = 0;
    let speedSteps = [3,5,10,15,20,25,30,35];
    let speedIndex = 0;

    let playerSpeed = 10;

    function drawRect(x,y,w,h,color) { ctx.fillStyle = color; ctx.fillRect(x,y,w,h); }
    function drawCircle(x,y,r,color) { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2); ctx.closePath(); ctx.fill(); }
    function drawText(text, x, y, color) { ctx.fillStyle = color; ctx.font = "20px Arial"; ctx.fillText(text, x, y); }

    function draw() {
      ctx.clearRect(0,0,canvas.width,canvas.height);
      drawRect(player.x, player.y, paddleWidth, paddleHeight, "cyan");
      drawRect(ai.x, ai.y, paddleWidth, paddleHeight, "magenta");
      drawCircle(ball.x, ball.y, ballRadius, "white");
      drawText("{{player}}: " + player.score, 100, 30, "cyan");
      drawText("AI: " + ai.score, canvas.width - 120, 30, "magenta");
      drawText("Ball Speed: " + ball.speed.toFixed(1), canvas.width/2 - 60, 30, "white");
    }

    function increaseSpeed() {
      if(speedIndex < speedSteps.length && hitCount >= speedSteps[speedIndex]) {
        ball.speed += 1;
        speedIndex++;
        let angle = Math.atan2(ball.dy, ball.dx);
        let directionX = ball.dx > 0 ? 1 : -1;
        ball.dx = directionX * ball.speed * Math.cos(angle);
        ball.dy = ball.speed * Math.sin(angle);
      }
    }

    function move() {
      // Player movement
      player.y += player.dy;
      if(player.y < 0) player.y = 0;
      if(player.y + paddleHeight > canvas.height) player.y = canvas.height - paddleHeight;

      // AI follows the ball
      ai.y += (ball.y - (ai.y + paddleHeight/2)) * 0.1;
      if(ai.y < 0) ai.y = 0;
      if(ai.y + paddleHeight > canvas.height) ai.y = canvas.height - paddleHeight;

      // Ball movement
      ball.x += ball.dx;
      ball.y += ball.dy;

      // Ball top/bottom collision
      if(ball.y + ballRadius > canvas.height) { ball.y = canvas.height - ballRadius; ball.dy *= -1; }
      if(ball.y - ballRadius < 0) { ball.y = ballRadius; ball.dy *= -1; }

      // Player paddle collision
      if(ball.x - ballRadius < player.x + paddleWidth && ball.y > player.y && ball.y < player.y + paddleHeight) {
        hitCount++;
        increaseSpeed();
        let collidePoint = (ball.y - (player.y + paddleHeight/2)) / (paddleHeight/2);
        let angleRad = collidePoint * Math.PI/4;
        ball.dx = ball.speed * Math.cos(angleRad);
        ball.dy = ball.speed * Math.sin(angleRad);
        if(ball.dx < 0) ball.dx = -ball.dx;
      }

      // AI paddle collision
      if(ball.x + ballRadius > ai.x && ball.y > ai.y && ball.y < ai.y + paddleHeight) {
        hitCount++;
        increaseSpeed();
        let collidePoint = (ball.y - (ai.y + paddleHeight/2)) / (paddleHeight/2);
        let angleRad = collidePoint * Math.PI/4;
        ball.dx = -ball.speed * Math.cos(angleRad);
        ball.dy = ball.speed * Math.sin(angleRad);
      }

      // Score
      if(ball.x < 0) { ai.score++; resetBall(); }
      if(ball.x > canvas.width) { player.score++; resetBall(); }
    }

    function resetBall() {
      ball.x = canvas.width/2;
      ball.y = canvas.height/2;
      ball.speed = 7;
      ball.dx = ball.speed * (Math.random() > 0.5 ? 1 : -1);
      ball.dy = ball.speed * (Math.random() > 0.5 ? 1 : -1);
      hitCount = 0;
      speedIndex = 0;
    }

    function game() { move(); draw(); }

    // Controls (Player: W/S)
    document.addEventListener("keydown", e => {
      if(e.key.toLowerCase() === "w") player.dy = -playerSpeed;
      if(e.key.toLowerCase() === "s") player.dy = playerSpeed;
    });

    document.addEventListener("keyup", e => {
      if(["w","s"].includes(e.key.toLowerCase())) player.dy = 0;
    });

    setInterval(game, 1000/60);
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(home_html)

@app.route("/start", methods=["POST"])
def start():
    player = request.form.get("player")
    return render_template_string(game_html, player=player)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

