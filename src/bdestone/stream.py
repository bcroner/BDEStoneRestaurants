import base64, hashlib, json, socket, struct, threading, time
from typing import Any

WS_MAGIC = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

class WebSocketBroadcaster:
    def __init__(self, host: str = "0.0.0.0", port: int = 8765) -> None:
        self.host, self.port = host, port
        self.clients: list[socket.socket] = []
        self.lock = threading.Lock()
        self._stop = threading.Event()

    def start(self) -> None:
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((self.host, self.port))
        srv.listen(8)
        srv.settimeout(0.5)
        threading.Thread(target=self._accept_loop, args=(srv,), daemon=True).start()

    def _accept_loop(self, srv: socket.socket) -> None:
        while not self._stop.is_set():
            try:
                conn, _ = srv.accept()
                req = conn.recv(4096).decode("utf-8", errors="ignore")
                key = next((line.split(":", 1)[1].strip() for line in req.splitlines() if line.lower().startswith("sec-websocket-key:")), "")
                accept = base64.b64encode(hashlib.sha1((key + WS_MAGIC).encode()).digest()).decode()
                handshake = (
                    "HTTP/1.1 101 Switching Protocols\r\n"
                    "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                    f"Sec-WebSocket-Accept: {accept}\r\n\r\n"
                )
                conn.sendall(handshake.encode())
                with self.lock:
                    self.clients.append(conn)
            except TimeoutError:
                continue
            except OSError:
                break

    def broadcast(self, payload: dict[str, Any]) -> None:
        data = json.dumps(payload).encode("utf-8")
        length = len(data)
        if length < 126:
            header = struct.pack("!BB", 0x81, length)
        elif length < 65536:
            header = struct.pack("!BBH", 0x81, 126, length)
        else:
            header = struct.pack("!BBQ", 0x81, 127, length)
        frame = header + data
        with self.lock:
            alive = []
            for c in self.clients:
                try:
                    c.sendall(frame)
                    alive.append(c)
                except OSError:
                    c.close()
            self.clients = alive

    def close(self) -> None:
        self._stop.set()
        with self.lock:
            for c in self.clients:
                c.close()
            self.clients.clear()

def stream_recipe(
    recipe_payload: dict[str, Any],
    udp_host: str = "127.0.0.1",
    udp_port: int = 5570,
    ws_port: int = 8765,
    speed: float = 3600.0,
) -> None:
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    ws = WebSocketBroadcaster(port=ws_port)
    ws.start()
    time.sleep(0.25)

    schedule = sorted(recipe_payload["execution_schedule"], key=lambda s: -s["t_minus_h"])
    print(f"[STREAM] Target UDP {udp_host}:{udp_port} (bdd_kitchen_sim / GrabABot) | WS ws://127.0.0.1:{ws_port} | speed={speed}x")

    for idx, step in enumerate(schedule):
        next_t = schedule[idx + 1]["t_minus_h"] if idx + 1 < len(schedule) else 0
        delta_h = max(0.0, step["t_minus_h"] - next_t)
        sleep_s = (delta_h * 3600.0) / max(1.0, speed)

        packet = {
            "source": "bcroner/BDEStoneRestaurants",
            "target": "bcroner/GrabABot",
            "sim": "bdd_kitchen_sim",
            "station": recipe_payload["station"],
            "slug": recipe_payload["slug"],
            "dish": recipe_payload["dish"],
            "diet_profile": recipe_payload["diet_profile"],
            "step_index": idx,
            "total_steps": len(schedule),
            "t_minus_h": step["t_minus_h"],
            "bot_action": step["bot_action"],
            "instruction": step["step"],
            "required_gear": recipe_payload["required_gear"],
            "ingredients_g": recipe_payload["ingredients_g"],
            "timestamp": time.time(),
        }
        raw = json.dumps(packet).encode("utf-8")
        udp_sock.sendto(raw, (udp_host, udp_port))
        ws.broadcast(packet)
        print(f"  -> T-{step['t_minus_h']:02d}h [{step['bot_action']}] {step['step']} (wait {sleep_s:.2f}s)")
        if sleep_s > 0:
            time.sleep(min(sleep_s, 10.0))

    done_packet = {
        "source": "bcroner/BDEStoneRestaurants",
        "event": "ORDER_COMPLETE",
        "slug": recipe_payload["slug"],
        "dish": recipe_payload["dish"],
        "timestamp": time.time(),
    }
    udp_sock.sendto(json.dumps(done_packet).encode("utf-8"), (udp_host, udp_port))
    ws.broadcast(done_packet)
    print(f"[STREAM] Completed & plated: {recipe_payload['dish']}")
    ws.close()
    udp_sock.close()

def stream_dinner_batch(
    courses: list[dict[str, Any]],
    udp_host: str = "127.0.0.1",
    udp_port: int = 5570,
    ws_port: int = 8765,
    speed: float = 18000.0,
) -> None:
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    ws = WebSocketBroadcaster(port=ws_port)
    ws.start()
    time.sleep(0.25)

    merged_events: list[dict[str, Any]] = []
    for course_idx, course in enumerate(courses, start=1):
        for step in course["execution_schedule"]:
            merged_events.append({
                "course_number": course_idx,
                "course_role": course["course_role"],
                "station": course["station"],
                "slug": course["slug"],
                "dish": course["dish"],
                "diet_profile": course["diet_profile"],
                "t_minus_h": step["t_minus_h"],
                "bot_action": step["bot_action"],
                "instruction": step["step"],
                "required_gear": course["required_gear"],
                "ingredients_g": course["ingredients_g"],
            })

    merged_events.sort(key=lambda e: (-e["t_minus_h"], e["course_number"]))
    print(f"[BATCH STREAM] {len(courses)} courses ({len(merged_events)} actuator steps) -> UDP {udp_host}:{udp_port} & WS :{ws_port} @ {speed}x")

    for idx, ev in enumerate(merged_events):
        next_t = merged_events[idx + 1]["t_minus_h"] if idx + 1 < len(merged_events) else 0
        delta_h = max(0.0, ev["t_minus_h"] - next_t)
        sleep_s = (delta_h * 3600.0) / max(1.0, speed)

        packet = {
            "source": "bcroner/BDEStoneRestaurants",
            "target": "bcroner/GrabABot",
            "sim": "bdd_kitchen_sim",
            "mode": "MULTI_COURSE_DINNER",
            "step_index": idx,
            "total_steps": len(merged_events),
            **ev,
            "timestamp": time.time(),
        }
        udp_sock.sendto(json.dumps(packet).encode("utf-8"), (udp_host, udp_port))
        ws.broadcast(packet)
        print(f"  -> T-{ev['t_minus_h']:02d}h [C{ev['course_number']}:{ev['course_role'].upper()}] [{ev['bot_action']}] {ev['dish']}: {ev['instruction']}")
        if sleep_s > 0:
            time.sleep(min(sleep_s, 10.0))

    summary = {
        "source": "bcroner/BDEStoneRestaurants",
        "event": "DINNER_SERVICE_COMPLETE",
        "courses_served": [c["dish"] for c in courses],
        "timestamp": time.time(),
    }
    udp_sock.sendto(json.dumps(summary).encode("utf-8"), (udp_host, udp_port))
    ws.broadcast(summary)
    print(f"[BATCH STREAM] Full dinner service complete ({len(courses)} courses served).")
    ws.close()
    udp_sock.close()
