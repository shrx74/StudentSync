import { dateTime, money } from './format'

const STATUS_LABELS = {
  pending: 'Pending',
  in_progress: 'In Progress',
  completed: 'Completed',
}

function conflictName(conflict) {
  return conflict.study_session || conflict.class_meeting
}

function conflictMessage(conflict) {
  return `"${conflictName(conflict)}" overlaps with "${conflict.work_shift}"`
}

function isInConflict(title, conflicts) {
  return conflicts.some(
    (conflict) => conflictName(conflict) === title || conflict.work_shift === title,
  )
}

function balanceTile(balance) {
  if (balance > 0) {
    return { id: 3, label: 'Balance', value: `+${money(balance)}`, tone: 'positive' }
  }

  if (balance < 0) {
    return { id: 3, label: 'Balance', value: `-${money(-balance)}`, tone: 'negative' }
  }

  return { id: 3, label: 'Balance', value: money(0) }
}

function financeTiles(finance, schedule) {
  const earnings = schedule.reduce((sum, item) => sum + (item.estimated_earnings || 0), 0)

  return [
    { id: 1, label: 'Estimated earnings today', value: money(earnings) },
    { id: 2, label: 'Income vs. expenses', value: `${money(finance.total_income)} / ${money(finance.total_expenses)}` },
    balanceTile(finance.balance),
  ]
}

function savingsGoals(targets) {
  return targets.map((target) => ({
    id: target.target_id,
    label: `Savings: ${target.target_name}`,
    value: `${money(target.total_saved)} / ${money(target.target_amount)}`,
    progress: target.percent,
    completed: target.completed,
  }))
}

export function toScheduleItems(schedule, conflicts) {
  return schedule.map((item, index) => ({
    id: index,
    time: item.end ? `${item.start} – ${item.end}` : `Due ${item.start}`,
    title: item.title,
    type: item.type,
    isConflict: isInConflict(item.title, conflicts),
  }))
}

export function toDashboard(data) {
  const conflicts = data.conflicts

  return {
    conflicts,
    conflictMessage: conflicts.length > 0 ? conflictMessage(conflicts[0]) : '',
    notifications: [
      ...conflicts.map((conflict, index) => ({
        id: `conflict-${index}`,
        type: 'conflict',
        title: 'Scheduling conflict',
        message: conflictMessage(conflict),
      })),
      ...data.reminders.map((reminder, index) => ({
        id: `reminder-${index}`,
        type: 'reminder',
        title: 'Due within 48 hours',
        message: `${reminder.title} · ${dateTime(reminder.due_date)}`,
      })),
    ],
    deadlines: data.reminders.map((reminder, index) => ({
      id: index,
      title: reminder.title,
      date: dateTime(reminder.due_date),
      status: STATUS_LABELS[reminder.status],
    })),
    finance: financeTiles(data.finance, data.schedule),
    savings: savingsGoals(data.finance.savings_targets),
  }
}
