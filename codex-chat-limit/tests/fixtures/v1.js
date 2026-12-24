const active = chats.filter(row => row.hasUnreadTurn);
const recent = unique([...active, ...chats]).slice(0,Math.max(3,active.length));
const label = {id:"header.recentTasks.seeAll",defaultMessage:"Show more"};
