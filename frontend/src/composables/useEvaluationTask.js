import { reactive } from 'vue'

export function useEvaluationTask() {
  const task = reactive({
    running: false,
    taskName: '',
    phaseLabel: '',
    progress: 0,
    statusText: '',
    status: 'idle', // idle | running | done | error
    error: '',
    result: null,
  })

  let _timer = null
  let _targetProgress = 0
  let _progressStep = 0
  let _clearTimerId = null

  function _clearTimer() {
    if (_timer) { clearInterval(_timer); _timer = null }
    if (_clearTimerId) { clearTimeout(_clearTimerId); _clearTimerId = null }
  }

  function startTask(taskName, phaseLabel) {
    _clearTimer()
    task.running = true
    task.taskName = taskName
    task.phaseLabel = phaseLabel
    task.progress = 0
    task.statusText = '正在连接远程模型...'
    task.status = 'running'
    task.error = ''
    task.result = null

    _targetProgress = 89 // max simulated progress before real completion
    _progressStep = 0

    _timer = setInterval(() => {
      _progressStep++
      if (_progressStep <= 3) {
        task.progress = Math.min(8, _progressStep * 3)
        task.statusText = '正在连接远程模型...'
      } else if (_progressStep <= 6) {
        task.progress = Math.min(25, 8 + (_progressStep - 3) * 6)
        task.statusText = '远程模型正在推理...'
      } else if (_progressStep <= 12) {
        task.progress = Math.min(60, 25 + (_progressStep - 6) * 5)
        task.statusText = '等待模型返回结果...'
      } else if (_progressStep <= 20) {
        task.progress = Math.min(82, 60 + (_progressStep - 12) * 2)
        task.statusText = '正在解析评测结果...'
      } else {
        const decay = 0.3 * Math.max(0, _progressStep - 20)
        task.progress = Math.min(_targetProgress, 82 + decay)
        task.statusText = '处理中...'
      }
    }, 600)
  }

  /** 启动批量任务 — 不使用模拟进度，由外部 updateProgress 驱动 */
  function startBatchTask(taskName, phaseLabel) {
    _clearTimer()
    task.running = true
    task.taskName = taskName
    task.phaseLabel = phaseLabel
    task.progress = 0
    task.statusText = '正在加载样本...'
    task.status = 'running'
    task.error = ''
    task.result = null
  }

  /** 外部更新进度（批量评测逐条更新） */
  function updateProgress(pct, text) {
    task.progress = Math.min(100, Math.max(0, pct))
    task.statusText = text || task.statusText
  }

  function finishTask(result) {
    _clearTimer()
    task.progress = 100
    task.status = 'done'
    task.statusText = '任务完成'
    task.running = false
    task.result = result
    // auto-clear after 3s
    _clearTimerId = setTimeout(() => { if (task.status === 'done') resetTask() }, 3000)
  }

  function pauseTask() {
    _clearTimer()
    task.running = false
    task.statusText = '已暂停'
  }

  function failTask(errorMsg) {
    _clearTimer()
    task.progress = 0
    task.status = 'error'
    task.statusText = '任务失败'
    task.error = errorMsg
    task.running = false
  }

  function resetTask() {
    _clearTimer()
    task.running = false
    task.progress = 0
    task.statusText = ''
    task.status = 'idle'
    task.error = ''
    task.result = null
  }

  return { task, startTask, startBatchTask, updateProgress, finishTask, pauseTask, failTask, resetTask }
}
