from sh import run
def openlab(pg):
    pg.click('#navLab'); pg.wait_for_timeout(900)
    pg.evaluate("document.querySelector('#labCourses [data-c=\"7\"]').click()"); pg.wait_for_timeout(1600)
def calc(pg):
    pg.click('#lcCalc'); pg.wait_for_timeout(700)
def task(pg):
    pg.click('#lcTask'); pg.wait_for_timeout(700)
def sol(pg):
    pg.evaluate("document.querySelector('#labCourses [data-c=\"15\"]').click()"); pg.wait_for_timeout(1400)
run([("/tmp/calc1.png",390,844,[openlab,calc]),
     ("/tmp/task1.png",390,844,[openlab,task]),
     ("/tmp/calc2.png",1280,900,[sol,calc])])
