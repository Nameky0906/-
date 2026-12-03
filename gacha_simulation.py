
import random
import statistics

# ==================================================
# 基本設定
# ==================================================

SIMULATIONS = 10000
TARGET_GEMS = 25
SEED = 20261203

random.seed(SEED)


# ==================================================
# 百分位數計算
# ==================================================

def percentile(data, p):
    arr = sorted(data)
    index = max(
        0,
        min(len(arr) - 1, int(len(arr) * p + 0.999999) - 1)
    )
    return arr[index]


# ==================================================
# 統計報告
# ==================================================

def report(name, results, theoretical_max=None):

    paid = [x["paid"] for x in results]
    actual = [x["actual"] for x in results]
    cost = [x["cost"] for x in results]
    free = [x["free"] for x in results]

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    print(f"模擬次數：       {len(results):,}")
    print(f"平均付費抽數：   {statistics.mean(paid):.2f}")
    print(f"平均實際抽數：   {statistics.mean(actual):.2f}")
    print(f"平均成本等值：   {statistics.mean(cost):.2f}")
    print(f"平均免費觸發：   {statistics.mean(free):.2f}")

    print("\n達成目標所需成本分布")
    print(f"中位數 P50：     {percentile(cost, 0.50):.2f}")
    print(f"P75：            {percentile(cost, 0.75):.2f}")
    print(f"P90：            {percentile(cost, 0.90):.2f}")
    print(f"P95：            {percentile(cost, 0.95):.2f}")
    print(f"P99：            {percentile(cost, 0.99):.2f}")

    print(f"\n模擬中最差成本： {max(cost):.2f}")

    if theoretical_max is not None:
        print(f"理論最差成本：   {theoretical_max:.2f}")


# ==================================================
# 第一池：一般卡池
# ==================================================

def simulate_pool1(start_progress, current_gems):

    gems = current_gems
    paid = 0
    actual = 0

    free_queue = 0
    pity_miss = 0
    cycle_progress = start_progress
    free_count = 0

    while gems < TARGET_GEMS:

        # 判斷免費抽或付費抽
        if free_queue > 0:
            free_queue -= 1
        else:
            paid += 1

        actual += 1

        # ------------------------------
        # 50抽保底
        # ------------------------------

        if pity_miss == 49:

            gems += 1
            pity_miss = 0

        else:

            r = random.random()

            if r < 0.025:
                # 2.5% 中1顆
                gems += 1
                pity_miss = 0

            elif r < 0.028:
                # 0.3% 中5顆
                gems += 5
                pity_miss = 0

            elif r < 0.038:
                # 1% 免費三抽
                free_queue += 3
                free_count += 1
                pity_miss += 1

            else:
                pity_miss += 1

        # ------------------------------
        # 循環進度獎勵
        # ------------------------------

        cycle_progress += 1

        if cycle_progress == 20:
            gems += 1

        elif cycle_progress == 40:
            gems += 1

        elif cycle_progress == 60:
            gems += 2
            cycle_progress = 0

    return {
        "paid": paid,
        "actual": actual,
        "cost": paid,
        "free": free_count,
        "gems": gems
    }


# ==================================================
# 第二池：特殊卡池
# ==================================================

def simulate_pool2():

    gems = 0
    paid = 0
    free_count = 0

    while gems < TARGET_GEMS:

        paid += 1

        # ------------------------------
        # 1.3% 免費抽觸發
        # ------------------------------

        if random.random() < 0.013:
            free_count += 1

        # ------------------------------
        # 0.1% 直接獲得25顆
        # ------------------------------

        jackpot = random.random() < 0.001

        # ------------------------------
        # 100抽送1顆
        # ------------------------------

        if paid == 100:
            gems += 1

        # ------------------------------
        # 大獎
        # ------------------------------

        if jackpot:
            gems += 25
            break

        # ------------------------------
        # 120抽保底25顆
        # ------------------------------

        if paid == 120:
            gems += 25
            break

    # 特殊池每抽等於一般池2抽成本
    # 免費獎勵等於一般池3抽成本

    cost = paid * 2 - free_count * 3
    cost = max(0, cost)

    return {
        "paid": paid,
        "actual": paid,
        "cost": cost,
        "free": free_count,
        "gems": gems
    }


# ==================================================
# 使用者輸入
# ==================================================

def get_integer(prompt, minimum, maximum=None):

    while True:

        try:
            value = int(input(prompt))

            if value < minimum:
                print(f"數值不能小於 {minimum}！")
                continue

            if maximum is not None and value > maximum:
                print(f"數值不能大於 {maximum}！")
                continue

            return value

        except ValueError:
            print("請輸入整數！")


# ==================================================
# 主程式
# ==================================================

if __name__ == "__main__":

    print("=" * 55)
    print("          GACHA 卡池期望值模擬器")
    print("=" * 55)

    print("\n【一般卡池起始設定】")

    start_progress = get_integer(
        "目前循環進度（0~59）：",
        0,
        59
    )

    current_gems = get_integer(
        "目前持有寶石數量：",
        0
    )

    print("\n【模擬設定】")
    print(f"目標寶石：{TARGET_GEMS}")
    print(f"模擬次數：{SIMULATIONS:,}")
    print(f"目前循環：{start_progress}/60")
    print(f"目前寶石：{current_gems}")

    # ------------------------------
    # 一般卡池
    # ------------------------------

    print("\n正在模擬一般卡池...")

    pool1_results = [
        simulate_pool1(start_progress, current_gems)
        for _ in range(SIMULATIONS)
    ]

    # ------------------------------
    # 特殊卡池
    # ------------------------------

    print("正在模擬特殊卡池...")

    pool2_results = [
        simulate_pool2()
        for _ in range(SIMULATIONS)
    ]

    # ------------------------------
    # 輸出結果
    # ------------------------------

    report(
        "第一池：一般卡池",
        pool1_results
    )

    report(
        "第二池：特殊卡池",
        pool2_results,
        theoretical_max=240
    )

    print("\n模擬全部完成！")
