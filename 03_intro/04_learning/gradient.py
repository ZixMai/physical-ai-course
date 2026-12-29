def step(w: float, x: float, y: float, rate: float):
    error = w * x - y
    new_w = w - rate * 2 * error * x
    return new_w, (new_w * x - y) ** 2


if __name__ == '__main__':
    for rate in (0.1, 0.3):
        w, loss = step(1, 2, 6, rate)
        print(f'{rate=}, {w=:.2f}, {loss=:.2f}')
