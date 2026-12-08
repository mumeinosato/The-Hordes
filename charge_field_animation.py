"""2つの電荷がつくる電場の強さ(スカラー場)を白黒のコントラストでリアルタイム表示する。

実行するとウィンドウが開き、閉じるまでアニメーションが動き続ける(ファイル出力なし)。
必要なライブラリ: numpy, pygame   (pip install numpy pygame)
"""

import numpy as np
import pygame

# ---- 表示範囲と格子 ---------------------------------------------------------
X_HALF, Y_HALF = 4.0, 3.0          # 表示範囲: x∈[-4,4], y∈[-3,3](縦横比 4:3)
NX, NY = 400, 300                  # 計算するピクセル数(重ければ減らす)
WIN_W, WIN_H = 800, 600            # ウィンドウの大きさ(縦横比を NX:NY と揃えて等倍に)

# 各ピクセル中心の座標。画面の上が +y になるよう y は上から下へ減らす
xs = np.linspace(-X_HALF, X_HALF, NX, dtype=np.float32)
ys = np.linspace(Y_HALF, -Y_HALF, NY, dtype=np.float32)
# pygame の surfarray は [x, y] の並びなので、その形で格子を作る
PX, PY = np.meshgrid(xs, ys, indexing="ij")    # 形は (NX, NY)

# ---- 電荷の運動 -------------------------------------------------------------
CHARGE_X = 1.75                    # 中心からの水平距離(赤: -1.75, 青: +1.75)
PERIOD = 5.0                       # 往復の周期 [秒]
AMPLITUDE = 4.2                    # 振幅(表示範囲の高さの半分 3.0 より大きい)
OMEGA = 2.0 * np.pi / PERIOD

# ---- 計算・白黒変換の定数(全フレーム共通の固定値) --------------------------
EPS = 0.03                         # 距離に足す微小値(発散防止)
# しきい値: 単独の電荷から距離 1.25 の位置の強さ(1/1.25)。
# 2電荷の中点(各電荷から 1.75)では 2/1.75≈1.14 としきい値を超えるので、
# 電荷が近づくと白い領域が2つをつなぐ橋のように変形する。
E_THRESHOLD = 0.8
STEEPNESS = 30.0                   # S字カーブの急さ(大きいほどグレーの帯が細い)
LOG_THRESHOLD = np.log(E_THRESHOLD)

FPS = 30
DOT_RADIUS = 7


def charge_positions(t):
    """時刻 t における赤・青の電荷の座標。同じ振幅・逆位相で上下に正弦運動する。"""
    y = AMPLITUDE * np.sin(OMEGA * t)
    return (-CHARGE_X, y), (CHARGE_X, -y)


def field_strength(red, blue):
    """全ピクセルについて電場の大きさを計算する。

    1つ目: ピクセル → 赤 へ向かうベクトル
    2つ目: 青 → ピクセル へ向かうベクトル
    どちらも大きさは「その電荷までの距離に反比例」させる。
    (単位ベクトル) / 距離 = (差ベクトル) / 距離^2 として求める。
    """
    # ピクセル → 赤
    rx = red[0] - PX
    ry = red[1] - PY
    dr = np.sqrt(rx * rx + ry * ry) + EPS
    inv_r2 = 1.0 / (dr * dr)

    # 青 → ピクセル
    bx = PX - blue[0]
    by = PY - blue[1]
    db = np.sqrt(bx * bx + by * by) + EPS
    inv_b2 = 1.0 / (db * db)

    ex = rx * inv_r2 + bx * inv_b2
    ey = ry * inv_r2 + by * inv_b2
    return np.sqrt(ex * ex + ey * ey)


def to_gray(e):
    """電場の大きさを白黒に変換する。

    log(E) をしきい値まわりの急なシグモイド(S字カーブ)に通すので、
    しきい値より強いところはほぼ白、弱いところはほぼ黒になり、
    境目だけがごく細いグレーの帯になる。基準は全フレーム固定。
    """
    z = STEEPNESS * (np.log(e) - LOG_THRESHOLD)
    g = 255.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))
    return g.astype(np.uint8)


def to_screen(p):
    """物理座標 (x, y) をウィンドウのピクセル座標に変換する。"""
    sx = (p[0] + X_HALF) / (2 * X_HALF) * WIN_W
    sy = (Y_HALF - p[1]) / (2 * Y_HALF) * WIN_H
    return round(sx), round(sy)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("2つの電荷がつくる電場の強さ")
    clock = pygame.time.Clock()

    field_surf = pygame.Surface((NX, NY), depth=8)          # 8bit の白黒(256階調)画像
    field_surf.set_palette([(i, i, i) for i in range(256)])

    start_ms = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False

        # 実時間で位置を決めるので、フレームが多少落ちても周期は正確に保たれる
        t = (pygame.time.get_ticks() - start_ms) / 1000.0
        red, blue = charge_positions(t)

        # 毎フレーム、全ピクセルの電場を計算し直して白黒画像にする
        pygame.surfarray.blit_array(field_surf, to_gray(field_strength(red, blue)))
        screen.blit(pygame.transform.smoothscale(field_surf.convert(), (WIN_W, WIN_H)), (0, 0))

        # 電荷の位置に小さな円を重ねる(白地でも見えるよう黒い縁取りをつける)(画面外のときは自然に見えなくなる)
        for pos, color in ((red, (230, 30, 30)), (blue, (30, 90, 255))):
            center = to_screen(pos)
            pygame.draw.circle(screen, (0, 0, 0), center, DOT_RADIUS + 2)
            pygame.draw.circle(screen, color, center, DOT_RADIUS)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
