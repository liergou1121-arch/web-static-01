(() => {
 const data=window.ORIGIN_NEWS||[],media=window.ORIGIN_NEWS_MEDIA;if(!media)return;
 document.querySelectorAll("[data-news-category]").forEach(list=>{
  const entries=data.filter(a=>a.category===list.dataset.newsCategory);
  if(!entries.length)return;
  const rows=entries.map(item=>{
   const li=document.createElement("li"),row=document.createElement("article");row.className="category-list-row";
   const cover=document.createElement("div");cover.className="category-list-cover";cover.setAttribute("role","img");media.apply(cover,media.cover(item));
   const copy=document.createElement("div");copy.className="category-list-copy";const title=document.createElement("h2");
   if(item.detail){const a=document.createElement("a");a.href="news-"+encodeURIComponent(item.id)+".html";a.textContent=item.title;title.append(a);}else title.textContent=item.title;
   const p=document.createElement("p");p.textContent=item.summary;copy.append(title,p);
   const date=document.createElement("time");date.className="category-list-date";date.dateTime=item.date;date.textContent=(item.dateLabel==="发布日期"?"发布":"资料整理")+" · "+item.date.replaceAll("-",".");
   row.append(cover,copy,date);li.append(row);return li;
  });list.replaceChildren(...rows);
 });
 document.querySelectorAll("[data-news-cover-id]").forEach(cover=>media.apply(cover,media.cover(data.find(a=>a.id===cover.dataset.newsCoverId))));
})();
