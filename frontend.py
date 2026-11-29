import streamlit as st
import requests
url="http://127.0.0.1:8000"
if "token" not in st.session_state:
    st.session_state.token=None
if "user" not in st.session_state:
    st.session_state.user=None
if "role" not in st.session_state:
    st.session_state.role=None
if st.session_state.token is None:
    tab1,tab2=st.tabs(["注册","登录"])
    with tab1:
        username1=st.text_input("账号名",key="reg_username")
        password1=st.text_input("密码",type="password",key="reg_password")
        role1=st.selectbox("身份",["普通用户","IT管理员"],key="reg_role")
        if st.button("注册",use_container_width=True):
            if username1 and password1 and role1:
                data1={"username":username1,"password":password1,"role":role1}
                item1=requests.post(f"{url}/api/add/username",json=data1)
                if item1.status_code==200:
                    st.success("注册成功,快去登录吧")
                else:
                    st.error("注册失败,已存在该账号")
            else:
                st.warning("账号名、密码、身份,都不能为空哦!")
    with tab2:
        username2=st.text_input("账号名",key="login_username")
        password2=st.text_input("密码",type="password",key="login_password")
        if st.button("登录",use_container_width=True):
            if username2 and password2:
                data2={"username":username2,"password":password2}
                item2=requests.post(f"{url}/api/add/password",json=data2)
                if item2.status_code==200:
                    book1=item2.json()
                    st.session_state.token=book1["token"]
                    st.session_state.role=book1["role"]
                    st.session_state.user=username2
                    st.success("登录成功")
                    st.rerun()
                elif item2.status_code==400:
                    st.error("登录失败,未找到该账号")
                else:
                    st.error("登录失败,密码错误")
            else:
                st.warning("账号名和密码不能为空哦!")
if not st.session_state.token is None:
    if not st.session_state.role is None:
        if st.button("退出登录"):
            st.session_state.token=None
            st.rerun()
        st.divider()
        my_headers={"token":st.session_state.token}
        if st.session_state.role=="普通用户":
            st.header(f"你好 {st.session_state.user} ,欢迎使用问题解答系统")
            books2=st.text_input("请输入你要上报的问题",key="reg_book")
            if st.button("上报",use_container_width=True):
                if books2:
                    item3=requests.post(f"{url}/api/ticket/create",json={"title":books2},headers=my_headers)
                    if item3.status_code==200:
                        st.success("上报成功")
                    else:
                        st.error("上报失败,这个问题已存在")
                else:
                    st.warning("问题不能为空哦!")
        if st.session_state.role=="IT管理员":
            st.header(f"你好 {st.session_state.user} ,欢迎使用问题处理接单平台")
            if st.button("刷新列表",use_container_width=True):
                st.rerun()
            items1=requests.get(f"{url}/api/ticket/list",headers=my_headers)
            st.subheader("当前问题列表:")
            if items1.status_code==200:
                books1=items1.json()
                st.write(books1)
            else:
                st.warning("暂无待解决的问题")
            tabs1,tabs2=st.tabs(["接单功能","完成订单功能"])
            with tabs1:
                ticket_id1=st.text_input("请输入你要接取的工单",key="reg_ticket_id")
                if st.button("接取",use_container_width=True):
                    if ticket_id1:
                        ticket_id1=int(ticket_id1)
                        itemss1=requests.put(f"{url}/api/ticket/handel/{int(ticket_id1)}",headers=my_headers)
                        if itemss1.status_code==200:
                            st.success("接单成功")
                        else:
                            st.error("接单失败,未找到该工单")
                    else:
                        st.warning("工单不能为空哦!")
            with tabs2:
                ticket_id2=st.text_input("请输入你要提交完成的工单")
                if st.button("提交",use_container_width=True):
                    if ticket_id2:
                        ticket_id2=int(ticket_id2)
                        itemss2=requests.delete(f"{url}/api/delete/create_id/{int(ticket_id2)}",headers=my_headers)
                        if itemss2.status_code==200:
                            st.success("结单成功")
                        else:
                            st.error("结单失败,未找到该工单")
                    else:
                        st.warning("工单不能为空哦!")