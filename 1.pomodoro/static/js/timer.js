/**
 * PomodoroTimer — 純粋なタイマーロジック（DOM依存なし）
 */
class PomodoroTimer {
  constructor(settings) {
    this.settings = {
      work_duration: settings.work_duration || 25,
      short_break: settings.short_break || 5,
      long_break: settings.long_break || 15,
      rounds: settings.rounds || 4,
    };
    this.currentMode = 'WORK';
    this.remainingSeconds = this.settings.work_duration * 60;
    this.totalSeconds = this.remainingSeconds;
    this.completedRounds = 0;
    this.isRunning = false;
    this._intervalId = null;
    this.onTick = null;       // コールバック: 毎秒呼ばれる
    this.onModeChange = null; // コールバック: モード切替時
    this.onComplete = null;   // コールバック: 全ラウンド完了時
  }

  /** タイマーを開始する */
  start() {
    if (this.isRunning) return;
    this.isRunning = true;
    this._intervalId = setInterval(() => this.tick(), 1000);
  }

  /** タイマーを一時停止する */
  pause() {
    this.isRunning = false;
    if (this._intervalId) {
      clearInterval(this._intervalId);
      this._intervalId = null;
    }
  }

  /** 現在のモードの初期時間に戻す */
  reset() {
    this.pause();
    this.remainingSeconds = this._getDuration(this.currentMode);
    this.totalSeconds = this.remainingSeconds;
    if (this.onTick) this.onTick(this);
  }

  /** 1秒進める */
  tick() {
    if (!this.isRunning || this.remainingSeconds <= 0) return;
    this.remainingSeconds--;
    if (this.onTick) this.onTick(this);
    if (this.remainingSeconds === 0) {
      this.pause();
      this.nextMode();
    }
  }

  /** 次のモードへ遷移する */
  nextMode() {
    if (this.currentMode === 'WORK') {
      this.completedRounds++;
      if (this.completedRounds >= this.settings.rounds) {
        this.currentMode = 'LONG_BREAK';
      } else {
        this.currentMode = 'SHORT_BREAK';
      }
    } else if (this.currentMode === 'LONG_BREAK') {
      this.completedRounds = 0;
      this.currentMode = 'WORK';
    } else {
      // SHORT_BREAK → WORK
      this.currentMode = 'WORK';
    }

    this.remainingSeconds = this._getDuration(this.currentMode);
    this.totalSeconds = this.remainingSeconds;
    if (this.onModeChange) this.onModeChange(this);
    if (this.onTick) this.onTick(this);
  }

  /** 指定モードに手動切替 */
  switchMode(mode) {
    this.pause();
    this.currentMode = mode;
    this.remainingSeconds = this._getDuration(mode);
    this.totalSeconds = this.remainingSeconds;
    if (this.onModeChange) this.onModeChange(this);
    if (this.onTick) this.onTick(this);
  }

  /** 残り時間を MM:SS 形式で返す */
  getDisplayTime() {
    const minutes = Math.floor(this.remainingSeconds / 60);
    const seconds = this.remainingSeconds % 60;
    return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
  }

  /** 進捗率（0〜1）を返す */
  getProgress() {
    if (this.totalSeconds === 0) return 0;
    return this.remainingSeconds / this.totalSeconds;
  }

  /** モード名からデュレーション（秒）を返す */
  _getDuration(mode) {
    switch (mode) {
      case 'WORK':        return this.settings.work_duration * 60;
      case 'SHORT_BREAK': return this.settings.short_break * 60;
      case 'LONG_BREAK':  return this.settings.long_break * 60;
      default:            return this.settings.work_duration * 60;
    }
  }

  /** モードの日本語ラベル */
  static getModeLabel(mode) {
    const labels = {
      WORK: '作業',
      SHORT_BREAK: '短い休憩',
      LONG_BREAK: '長い休憩',
    };
    return labels[mode] || mode;
  }
}
