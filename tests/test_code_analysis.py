
from agents.code_analysis_agent import CodeAnalysisAgent

agent = CodeAnalysisAgent()

code = '''
def process_data():
    print("Debugging")

    try:
        for i in range(5):
            if i > 2:
                while i < 4:
                    print(i)
    except:
        pass


def very_long_function():
    a = 1
    b = 2
    c = 3
    d = 4
    e = 5
    f = 6
    g = 7
    h = 8
    i = 9
    j = 10
    k = 11
    l = 12
    m = 13
    n = 14
    o = 15
    p = 16
    q = 17
    r = 18
    s = 19
    t = 20
    u = 21
    return a
'''

findings = agent.analyze(code)

print("\n========== CODE ANALYSIS RESULTS ==========")

for finding in findings:
    print(finding)

print("\nTotal findings:", len(findings))
